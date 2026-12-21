# Databricks notebook source
"""Check the raw LearnHub file uploaded to the Unity Catalog volume."""

import csv
import hashlib
from pathlib import Path
from uuid import UUID


def validate(path, expected_digest, expected_rows):
    with path.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != expected_digest:
            raise ValueError("The raw enrollment checksum differs from the export.")
    expected_columns = ["enrollment_id", "course_id", "course_title", "created_at", "updated_at", "completed_at"]
    with path.open(encoding="utf-8", newline="") as file:
        records = csv.DictReader(file)
        if records.fieldnames != expected_columns:
            raise ValueError("The raw enrollment columns differ from the expected schema.")
        ids = set()
        for row in records:
            enrollment = UUID(row["enrollment_id"])
            UUID(row["course_id"])
            if enrollment in ids or not row["created_at"] or not row["updated_at"]:
                raise ValueError("The raw enrollment file contains a duplicate ID or a missing timestamp.")
            ids.add(enrollment)
        if len(ids) != expected_rows:
            raise ValueError("The raw enrollment row count differs from the export.")
    print(f"Validated {len(ids)} enrollment rows in {path.name}.")


if "dbutils" in globals():
    for name in ("file", "sha256", "rows"):
        dbutils.widgets.text(name, "")
    path = Path(dbutils.widgets.get("file"))
    if not path.is_absolute() or not path.is_relative_to("/Volumes") or ".." in path.parts:
        raise ValueError("The input must be a Unity Catalog volume file.")
    validate(path, dbutils.widgets.get("sha256"), int(dbutils.widgets.get("rows")))
