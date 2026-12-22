# Databricks notebook source
"""Load validated LearnHub enrollment batches from Unity Catalog into Delta."""

from datetime import date
import hashlib
import json
from pathlib import Path
import re

from pyspark.sql import functions as F


RAW_COLUMNS = ("enrollment_id", "course_id", "course_title", "created_at", "updated_at", "completed_at")
TABLE_SCHEMAS = {
    "bronze": """
        enrollment_id STRING, course_id STRING, course_title STRING, created_at STRING,
        updated_at STRING, completed_at STRING, batch_date DATE, source_file STRING, source_sha256 STRING
    """,
    "silver": """
        enrollment_id STRING, course_id STRING, course_title STRING, created_at TIMESTAMP,
        updated_at TIMESTAMP, completed_at TIMESTAMP, batch_date DATE
    """,
    "gold": "activity_date DATE, course_id STRING, course_title STRING, enrollments BIGINT, completions BIGINT",
    "load_batches": "batch_date DATE, source_sha256 STRING, row_count BIGINT, loaded_at TIMESTAMP",
}


def create_tables(spark, volume):
    if len(volume.parts) != 5 or volume.parts[:2] != ("/", "Volumes"):
        raise ValueError("Set volume to /Volumes/<catalog>/<schema>/<volume>.")
    catalog, schema = volume.parts[2:4]
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) for name in (catalog, schema)):
        raise ValueError("The catalog and schema must use plain identifiers.")
    tables = {layer: f"`{catalog}`.`{schema}`.`learnhub_enrollment_{layer}`" for layer in TABLE_SCHEMAS}
    for layer, definition in TABLE_SCHEMAS.items():
        spark.sql(f"CREATE TABLE IF NOT EXISTS {tables[layer]} ({definition}) USING DELTA")
    return tables


def read_receipt(receipt_path, volume):
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    day = date.fromisoformat(receipt["batch_date"])
    path = volume / "enrollments" / f"date={day}" / "enrollments.csv"
    if receipt_path.stem != day.isoformat() or receipt["file"] != str(path):
        raise ValueError(f"The validation receipt does not identify the expected batch for {day}.")
    if not re.fullmatch(r"[0-9a-f]{64}", receipt["sha256"]) or type(receipt["rows"]) is not int or receipt["rows"] < 0:
        raise ValueError(f"Invalid validation receipt for {day}.")
    return day, path, receipt["sha256"], receipt["rows"]


def enrollments(spark, path, digest, rows, day):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise ValueError(f"The file for {day} differs from the validation receipt.")
    raw = (spark.read.schema(", ".join(f"{name} STRING" for name in RAW_COLUMNS))
           .options(header=True, multiLine=True, enforceSchema=False, mode="FAILFAST").csv(str(path))
           .withColumn("batch_date", F.lit(day)).withColumn("source_file", F.lit(str(path)))
           .withColumn("source_sha256", F.lit(digest)))
    typed = raw.select(
        F.lower("enrollment_id").alias("enrollment_id"), F.lower("course_id").alias("course_id"),
        "course_title", F.expr("try_cast(created_at AS TIMESTAMP)").alias("created_at"),
        F.expr("try_cast(updated_at AS TIMESTAMP)").alias("updated_at"),
        F.expr("try_cast(completed_at AS TIMESTAMP)").alias("completed_at"),
        F.col("completed_at").alias("raw_completed_at"), "batch_date",
    )
    invalid = (F.col("enrollment_id").isNull() | F.col("course_id").isNull() | F.col("created_at").isNull()
               | F.col("updated_at").isNull() | (F.col("raw_completed_at").isNotNull() & F.col("completed_at").isNull()))
    counts = typed.agg(F.count("*").alias("rows"), F.countDistinct("enrollment_id").alias("unique_ids"),
                       F.count(F.when(invalid, 1)).alias("invalid_rows")).first()
    if counts.rows != rows or counts.unique_ids != rows or counts.invalid_rows:
        raise ValueError(f"Enrollment row, uniqueness, or timestamp checks failed for {day}.")
    return raw, typed.drop("raw_completed_at")


def load_batch(spark, tables, day, path, digest, rows):
    raw, typed = enrollments(spark, path, digest, rows, day)
    raw.createOrReplaceTempView("learnhub_raw_batch")
    typed.createOrReplaceTempView("learnhub_typed_batch")
    spark.sql(f"""
        MERGE INTO {tables['bronze']} AS target USING learnhub_raw_batch AS source
        ON target.batch_date = source.batch_date AND target.enrollment_id = source.enrollment_id
        WHEN NOT MATCHED THEN INSERT *
    """)
    spark.sql(f"""
        MERGE INTO {tables['silver']} AS target USING learnhub_typed_batch AS source
        ON target.enrollment_id = source.enrollment_id
        WHEN MATCHED AND source.updated_at > target.updated_at THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)
    spark.sql(f"""
        INSERT OVERWRITE TABLE {tables['gold']}
        WITH events AS (
            SELECT to_date(from_utc_timestamp(created_at, 'Asia/Dhaka')) AS activity_date,
                   course_id, course_title, updated_at, 1 AS enrollments, 0 AS completions
            FROM {tables['silver']}
            UNION ALL
            SELECT to_date(from_utc_timestamp(completed_at, 'Asia/Dhaka')) AS activity_date,
                   course_id, course_title, updated_at, 0 AS enrollments, 1 AS completions
            FROM {tables['silver']} WHERE completed_at IS NOT NULL
        )
        SELECT activity_date, course_id, max_by(course_title, struct(updated_at, course_title)),
               sum(enrollments), sum(completions)
        FROM events GROUP BY activity_date, course_id
    """)
    bronze_rows = spark.table(tables["bronze"]).where(F.col("batch_date") == day).count()
    silver = spark.table(tables["silver"]).agg(F.count("*").alias("rows"),
                                               F.count("completed_at").alias("completions")).first()
    gold = spark.table(tables["gold"]).agg(F.count("*").alias("rows"), F.sum("enrollments").alias("enrollments"),
                                           F.sum("completions").alias("completions")).first()
    if bronze_rows != rows or (gold.enrollments or 0) != silver.rows or (gold.completions or 0) != silver.completions:
        raise ValueError(f"Loaded enrollment totals did not reconcile for {day}.")
    (spark.createDataFrame([(day, digest, rows)], "batch_date DATE, source_sha256 STRING, row_count BIGINT")
     .withColumn("loaded_at", F.current_timestamp()).createOrReplaceTempView("learnhub_loaded_batch"))
    spark.sql(f"""
        MERGE INTO {tables['load_batches']} AS target USING learnhub_loaded_batch AS source
        ON target.batch_date = source.batch_date
        WHEN NOT MATCHED THEN INSERT *
    """)
    return {"batch_date": day.isoformat(), "source_rows": rows, "bronze_batch_rows": bronze_rows,
            "silver_rows": silver.rows, "gold_rows": gold.rows, "gold_enrollments": gold.enrollments or 0,
            "gold_completions": gold.completions or 0}


def run(spark, volume, batch_date):
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    tables = create_tables(spark, volume)
    directory = volume / "enrollments" / "_validated"
    loaded = {row.batch_date: row.source_sha256 for row in spark.table(tables["load_batches"]).collect()}
    if batch_date:
        receipts = [directory / f"{date.fromisoformat(batch_date).isoformat()}.json"]
        if not receipts[0].is_file():
            raise ValueError(f"No validation receipt exists for {batch_date}.")
    else:
        receipts = sorted(directory.glob("*.json"))

    results = []
    for receipt_path in receipts:
        day, path, digest, rows = read_receipt(receipt_path, volume)
        if day in loaded and loaded[day] != digest:
            raise ValueError(f"The validated file for the already loaded batch {day} has changed.")
        if batch_date or day not in loaded:
            result = load_batch(spark, tables, day, path, digest, rows)
            print(json.dumps(result))
            results.append(result)
    if not results:
        print("No new validated enrollment batches to load.")
    return {"batches_processed": len(results), "batches": results}


if "dbutils" in globals():
    dbutils.widgets.text("volume", "/Volumes/workspace/default/learnhub_raw")
    dbutils.widgets.text("batch_date", "")
    result = run(spark, Path(dbutils.widgets.get("volume")), dbutils.widgets.get("batch_date").strip())
    dbutils.notebook.exit(json.dumps(result))
