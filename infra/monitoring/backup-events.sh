#!/usr/bin/env bash
set -u

if (($# == 0)); then
  echo 'Usage: learnhub-backup-events COMMAND [ARG ...]' >&2
  exit 2
fi

status_file=${LEARNHUB_BACKUP_STATUS_FILE:-/var/log/learnhub/backup-status.jsonl}
job_name="host-backup-$(date -u +%Y%m%dT%H%M%SZ)-$$"

record_status() {
  if ! printf '{"job_name":"%s","status":"%s","exit_code":%d,"timestamp":"%s"}\n' \
    "$job_name" "$1" "$2" "$(date -u +%FT%TZ)" >> "$status_file"; then
    echo "Could not record backup status $1" >&2
  fi
}

record_status started 0
"$@"
backup_result=$?
if ((backup_result == 0)); then
  record_status succeeded "$backup_result"
else
  record_status failed "$backup_result"
fi
exit "$backup_result"
