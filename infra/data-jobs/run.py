"""Run the PROD enrollment export or upload a completed database backup."""

import argparse
import csv
from datetime import datetime, time, timedelta, timezone
import hashlib
from http.client import HTTPSConnection
import io
import json
import os
from pathlib import Path
import re
import socket
import sys
from time import monotonic, sleep
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

import boto3
from boto3.s3.transfer import TransferConfig
import psycopg


LOCAL = ZoneInfo("Asia/Dhaka")
WORK = Path("/work")
CHECKPOINT = "enrollments/_state/checkpoint.json"
BACKUP_FILES = (
    "postgres/users_db.dump",
    "postgres/courses_db.dump",
    "postgres/enrollment_db.dump",
    "mongodb/notifications_db.archive.gz",
)
MAX_CSV_BYTES = 32 * 1024 * 1024


def now():
    return datetime.now(timezone.utc)


def announce(status, **details):
    print(json.dumps({
        "job_name": os.environ.get("JOB_NAME", "manual-data-job"),
        "status": status,
        "exit_code": int(status == "failed"),
        "timestamp": now().isoformat(timespec="seconds"),
        **details,
    }, separators=(",", ":")), flush=True)


def allowed_day():
    today = now().astimezone(LOCAL).date()
    return today.weekday() < 5 and today.isoformat() not in os.getenv("EXCLUDED_DATES", "").split()


def aws_session():
    token = Path("/var/run/secrets/data-jobs/token").read_bytes()
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(36)
        client.connect("/credentials/credentials.sock")
        client.sendall(token + b"\n")
        with client.makefile("rb") as response:
            credentials = json.loads(response.readline(16384))
    if "error" in credentials:
        raise RuntimeError("The node credential broker rejected the job.")
    return boto3.Session(
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"],
        region_name=os.environ["AWS_REGION"],
    )


def object_at(s3, bucket, key, limit):
    listing = s3.list_objects_v2(Bucket=bucket, Prefix=key, MaxKeys=1)
    if not any(obj["Key"] == key for obj in listing.get("Contents", [])):
        return None
    item = s3.get_object(Bucket=bucket, Key=key)
    with item["Body"] as stream:
        body = stream.read(limit + 1)
    if len(body) > limit:
        raise ValueError("An S3 object exceeded its configured size limit.")
    return body, item["ETag"]


def save_checkpoint(s3, bucket, state, etag):
    guard = {"IfMatch": etag} if etag else {"IfNoneMatch": "*"}
    result = s3.put_object(
        Bucket=bucket, Key=CHECKPOINT, Body=json.dumps(state).encode(),
        ContentType="application/json", **guard,
    )
    return result["ETag"]


def timestamp(value):
    date_time = datetime.fromisoformat(value)
    if date_time.tzinfo is None:
        raise ValueError("The export timestamp must include a UTC offset.")
    return date_time.astimezone(timezone.utc)


def export_window():
    local_now = now().astimezone(LOCAL)
    upper = datetime.combine(local_now.date(), time(15, 25), LOCAL)
    if upper > local_now:
        upper -= timedelta(days=1)
    return upper.astimezone(timezone.utc)


def read_enrollments(lower, upper):
    with psycopg.connect(
        host="postgres", dbname="enrollment_db", user="learnhub_enrollment_export",
        password=os.environ["ENROLLMENT_EXPORT_DB_PASSWORD"], connect_timeout=10,
        options="-c default_transaction_read_only=on -c statement_timeout=120000 -c timezone=UTC",
    ) as connection, connection.cursor() as cursor:
        with cursor.copy(
            """COPY (
                 SELECT id AS enrollment_id, course_id, course_title, created_at, updated_at, completed_at
                 FROM public.enrollments
                 WHERE updated_at >= %s AND updated_at < %s
                 ORDER BY updated_at, id
               ) TO STDOUT WITH (FORMAT CSV, HEADER)""",
            (lower, upper),
        ) as records:
            data = bytearray()
            for block in records:
                data.extend(block)
                if len(data) > MAX_CSV_BYTES:
                    raise ValueError("Enrollment export exceeded the batch size limit.")
    return bytes(data)


def workspace_call(method, path, token, body=None, content_type="application/json", expected=(200, 204)):
    origin = urlsplit(os.environ["DATABRICKS_WORKSPACE"])
    if (origin.scheme != "https" or not origin.hostname or
            not origin.hostname.endswith(".cloud.databricks.com") or
            origin.username or origin.password or origin.port or
            origin.path not in ("", "/") or origin.query or origin.fragment):
        raise ValueError("Set DATABRICKS_WORKSPACE to the approved HTTPS workspace origin.")
    client = HTTPSConnection(origin.hostname, timeout=45)
    try:
        client.request(method, path, body, {
            "Authorization": f"Bearer {token}", "Content-Type": content_type,
        })
        with client.getresponse() as response:
            if response.status not in expected:
                raise RuntimeError(f"Databricks {method} returned HTTP {response.status}.")
            data = response.read(MAX_CSV_BYTES + 1)
            if len(data) > MAX_CSV_BYTES:
                raise ValueError("The Databricks response exceeded the batch size limit.")
            return data
    finally:
        client.close()


def publish_to_databricks(token, key, payload, digest, row_count):
    base = os.environ["DATABRICKS_VOLUME"].rstrip("/")
    if not re.fullmatch(r"/Volumes/(?:[A-Za-z0-9_-]+/){2}[A-Za-z0-9_-]+", base):
        raise ValueError("Set DATABRICKS_VOLUME to /Volumes/catalog/schema/volume.")
    volume_file = f"{base}/{key}"
    for directory in (f"{base}/enrollments", volume_file.rsplit("/", 1)[0]):
        workspace_call("PUT", "/api/2.0/fs/directories" + quote(directory), token)
    files_path = "/api/2.0/fs/files" + quote(volume_file)
    workspace_call("PUT", files_path + "?overwrite=false", token,
                   body=payload, content_type="application/octet-stream", expected=(200, 204, 409))
    remote = workspace_call("GET", files_path, token)
    if hashlib.sha256(remote).hexdigest() != digest:
        raise ValueError("The Unity Catalog file differs from the retained S3 export.")
    response = workspace_call("POST", "/api/2.2/jobs/run-now", token, body=json.dumps({
        "job_id": int(os.environ["DATABRICKS_VALIDATION_JOB"]),
        "idempotency_token": hashlib.sha256(f"{volume_file}\n{digest}".encode()).hexdigest(),
        "job_parameters": {"file": volume_file, "sha256": digest, "rows": str(row_count)},
    }).encode())
    return json.loads(response)["run_id"]


def wait_for_validation(token, run_id):
    deadline = monotonic() + 720
    while monotonic() < deadline:
        response = workspace_call("GET", f"/api/2.2/jobs/runs/get?run_id={int(run_id)}", token)
        state = json.loads(response).get("state", {})
        if state.get("result_state") == "SUCCESS":
            return
        if state.get("life_cycle_state") in {"TERMINATED", "SKIPPED", "INTERNAL_ERROR"}:
            raise RuntimeError("The Databricks raw validation job failed.")
        sleep(10)
    raise TimeoutError("The Databricks raw validation job did not finish in time.")


def export_enrollments():
    if not allowed_day():
        announce("skipped")
        return
    session = aws_session()
    s3 = session.client("s3")
    bucket = os.environ["RAW_BUCKET"]
    saved = object_at(s3, bucket, CHECKPOINT, 8192)
    state, etag = (json.loads(saved[0]), saved[1]) if saved else (
        {"through_utc": timestamp(os.environ["EXPORT_FROM_UTC"]).isoformat()}, None,
    )
    previous = timestamp(state["through_utc"])
    if "pending_utc" not in state:
        cutoff = export_window()
        if cutoff <= previous:
            announce("skipped", reason="window_already_exported")
            return
        state["pending_utc"] = cutoff.isoformat()
        etag = save_checkpoint(s3, bucket, state, etag)
    else:
        cutoff = timestamp(state["pending_utc"])
    day = cutoff.astimezone(LOCAL).date()
    key = f"enrollments/date={day}/enrollments.csv"
    retained = object_at(s3, bucket, key, MAX_CSV_BYTES)
    # Replay a short overlap so a late database commit can be seen by the next load.
    if retained is None:
        lower = max(timestamp(os.environ["EXPORT_FROM_UTC"]), previous - timedelta(minutes=10))
        payload = read_enrollments(lower, cutoff)
        s3.put_object(Bucket=bucket, Key=key, Body=payload, IfNoneMatch="*", ContentType="text/csv")
        retained = object_at(s3, bucket, key, MAX_CSV_BYTES)
        if not retained or retained[0] != payload:
            raise RuntimeError("Could not verify the newly stored S3 batch.")
    payload = retained[0]
    rows = csv.reader(io.StringIO(payload.decode("utf-8")))
    next(rows)
    row_count = sum(1 for _ in rows)
    digest = hashlib.sha256(payload).hexdigest()
    token = session.client("ssm").get_parameter(
        Name=os.environ["DATABRICKS_TOKEN_PARAMETER"], WithDecryption=True,
    )["Parameter"]["Value"]
    run_id = publish_to_databricks(token, key, payload, digest, row_count)
    announce("validating", validation_run_id=run_id)
    wait_for_validation(token, run_id)
    save_checkpoint(s3, bucket, {"through_utc": cutoff.isoformat()}, etag)
    announce("succeeded", key=key, rows=row_count, sha256=digest, validation_run_id=run_id)


def upload_backup():
    if (WORK / "skip").is_file():
        return
    s3 = aws_session().client("s3")
    bucket = os.environ["BACKUP_BUCKET"]
    job = os.environ["JOB_NAME"]
    if not re.fullmatch(r"[a-z0-9-]+", job):
        raise ValueError("Malformed backup Job name.")
    pod_uid = os.environ["POD_UID"]
    if not re.fullmatch(r"[0-9a-f-]{36}", pod_uid):
        raise ValueError("Malformed backup Pod UID.")
    prefix = f'prod/{(WORK / "date").read_text().strip()}/{job}-{pod_uid}'
    files = []
    for name in BACKUP_FILES:
        path = WORK / name
        size = path.stat().st_size
        if not size:
            raise ValueError(f"The {name} dump is empty.")
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        s3.upload_file(str(path), bucket, f"{prefix}/{name}", ExtraArgs={"ChecksumAlgorithm": "SHA256"},
                       Config=TransferConfig(max_concurrency=1, use_threads=False))
        files.append({"name": name, "bytes": size, "sha256": digest})
    key = f"{prefix}/manifest.json"
    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps({"files": files}).encode(),
                  IfNoneMatch="*", ContentType="application/json")
    announce("succeeded", manifest=key, files=len(files))


def prepare_backup():
    if not allowed_day():
        (WORK / "skip").touch()
        announce("skipped")
        return
    (WORK / "date").write_text(now().astimezone(LOCAL).date().isoformat())
    for name in ("postgres", "mongodb"):
        path = WORK / name
        path.mkdir(exist_ok=True)
        path.chmod(0o2770)
    announce("started")


def main():
    commands = {"enrollment-export": export_enrollments, "backup-prepare": prepare_backup,
                "database-backup": upload_backup}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=commands)
    mode = parser.parse_args().job
    try:
        if mode == "enrollment-export" and allowed_day():
            announce("started")
        commands[mode]()
    except Exception as error:
        # Exceptions from clients can contain connection details. Keep the event safe for Loki.
        announce("failed", failure_type=type(error).__name__)
        sys.exit(1)


if __name__ == "__main__":
    main()
