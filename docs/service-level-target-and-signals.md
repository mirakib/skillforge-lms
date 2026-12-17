# LearnHub service-level target and monitoring signals

**Task** W3-S2-T1 · [Redmine #660800](https://redmine.bjitgroup.com/issues/660800)

**Status** Proposed for reviewer agreement. Record the reviewer, agreed measurement date, and approval reference in Redmine.

## Learner availability

The service-level indicator (SLI) measures whether a learner can open the public course catalog through PROD ingress. The service-level objective (SLO) is the target for that result. The probe exercises the public route, the Courses API, and its PostgreSQL query. [BRD availability target](01-brd.md#7-non-functional--enterprise-compliance-requirements)

| Item | Specification |
|---|---|
| **Proposed objective** | At least **99.0%** successful learner availability probes. |
| **Probe** | `GET /api/courses/catalog` through the current public PROD origin, with one request per minute from a monitor outside the PROD instance. |
| **Successful sample** | HTTP **200** and a valid JSON array within **5 seconds**. An empty array is valid. |
| **Failed sample** | Connection or DNS failure, timeout, non-200 response, or invalid response body. Keep the original result for each scheduled slot without replacing a failure with a retry. |
| **Measurement window** | One agreed operating day from **09:00 inclusive to 17:00 exclusive**, **Asia/Dhaka**. This gives **480** scheduled minute slots. Apply the published weekday and holiday schedule. [PROD schedule](04-technical-specification.md#16-operations-and-maintenance) |
| **Eligible slots** | Every scheduled probe during the approved window. In-window startup delays and unplanned outages remain eligible. Weekends, holidays, and time outside operating hours are excluded. |
| **Missing samples** | Report missed slots separately from request failures. The proposed calculation keeps both in the denominator so monitor gaps cannot inflate the result. |
| **Recorded fields** | UTC timestamp, environment, probe path, status code, latency, and a failure category. Keep request credentials and response bodies out of the evidence. |

```text
Availability (%) = 100 × successful samples ÷ eligible scheduled slots
Eligible slots = successes + failures + missing samples
```

For example, **476 successes out of 480 slots = 99.17%**, which meets the proposed target. Compare the unrounded result against 99.0%. The BRD also proposes a separate performance target of **p95 ≤ 2 seconds** for catalog and progress requests at **10 concurrent pilot users**. The five-second timeout above defines the availability probe. [BRD availability and performance targets](01-brd.md#7-non-functional--enterprise-compliance-requirements)

### Set up the observation

1. Agree on the measurement date, target, and missing-sample rule with the reviewer. Record the local window and its UTC equivalent. **09:00–17:00 Asia/Dhaka** corresponds to **03:00–11:00 UTC**.
2. Use Ubuntu WSL or another monitor that stays on for the full window and can reach the public PROD ingress. Confirm the public PROD origin for that day, since the EC2 public address can change after a stop/start. Use the public origin for the SLI and loopback access for cluster diagnosis. [PROD address lookup](argo-deployment.md#open-and-check-learnhub)
3. Confirm that Python 3, `curl`, and the `Asia/Dhaka` time zone are available on the monitor. Start the collector before **09:00** so EC2 boot and app initialization are measured from the start of the service window.
4. Run one check per scheduled minute. The collector below records an overdue slot as `MISSING` if it cannot start the request within 10 seconds of that slot. It preserves the HTTP code and curl exit code for failure diagnosis.

### Collect PROD availability samples

Set **`PROD_URL`** to the live ingress origin and **`SLO_DAY`** to the agreed workday in **`YYYY-MM-DD`** form. Run this from the monitor shell. The output is a CSV with one row per scheduled slot.

```bash
PROD_URL='http://<current-prod-host>'
SLO_DAY='YYYY-MM-DD'
PROBE_CSV="660808-catalog-probes-${SLO_DAY}-$(date -u +%s).csv"

python3 -u - "$PROD_URL" "$SLO_DAY" >"$PROBE_CSV" <<'PY'
import csv
from datetime import date, datetime, time, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

origin = urlsplit(sys.argv[1])
if (origin.scheme not in {"http", "https"} or not origin.hostname
    or origin.username or origin.password or origin.path not in {"", "/"}
    or origin.query or origin.fragment):
    raise SystemExit("Set PROD_URL to the public PROD origin")

day = date.fromisoformat(sys.argv[2])
if day.weekday() >= 5:
    raise SystemExit("Choose an agreed operating weekday")

route = "/api/courses/catalog"
url = f"{origin.scheme}://{origin.netloc}{route}"
start = datetime.combine(day, time(9), ZoneInfo("Asia/Dhaka")).astimezone(timezone.utc)
writer = csv.writer(sys.stdout)
writer.writerow(("scheduled_utc", "started_utc", "environment", "path",
                 "result", "http_status", "curl_exit", "latency_ms", "reason"))

with TemporaryDirectory() as directory:
    body = Path(directory) / "response"
    for minute in range(480):
        slot = start + timedelta(minutes=minute)
        delay = (slot - datetime.now(timezone.utc)).total_seconds()
        if delay > 0:
            sleep(delay)
        started = datetime.now(timezone.utc)
        if started - slot > timedelta(seconds=10):
            writer.writerow((slot.isoformat(), "", "prod", route, "MISSING", "", "", "", "slot_missed"))
            continue

        check = subprocess.run(
            ["curl", "--silent", "--show-error", "--max-time", "5",
             "--output", str(body), "--write-out", "%{http_code} %{time_total}", url],
            capture_output=True, text=True,
        )
        fields = check.stdout.split()
        status = fields[0] if fields else ""
        latency = round(1000 * float(fields[1])) if len(fields) == 2 else ""
        result, reason = "FAIL", "http_status"
        if check.returncode:
            reason = {6: "dns", 7: "connection", 28: "timeout"}.get(check.returncode, "transport")
        elif status == "200":
            try:
                data = json.loads(body.read_bytes())
            except (OSError, ValueError):
                data = None
            result, reason = ("PASS", "") if isinstance(data, list) else ("FAIL", "invalid_catalog")
        writer.writerow((slot.isoformat(), started.isoformat(), "prod", route,
                         result, status, check.returncode, latency, reason))
PY
```

### Calculate and record the result

Use the CSV from the collector. The calculation checks slot timestamps, rejects duplicate slots, and counts unrecorded slots as missing if the monitor stopped early. Save the printed summary alongside the raw CSV.

```bash
python3 - "$PROBE_CSV" "$SLO_DAY" <<'PY'
from collections import Counter
import csv
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

day = date.fromisoformat(sys.argv[2])
start = datetime.combine(day, time(9), ZoneInfo("Asia/Dhaka")).astimezone(timezone.utc)
end = start + timedelta(hours=8)
expected = {start + timedelta(minutes=i) for i in range(480)}
samples = {}
with Path(sys.argv[1]).open(newline="", encoding="utf-8") as evidence:
    for row in csv.DictReader(evidence):
        slot = datetime.fromisoformat(row["scheduled_utc"])
        result = row["result"]
        if (slot not in expected or slot in samples
            or row["environment"] != "prod" or row["path"] != "/api/courses/catalog"
            or result not in {"PASS", "FAIL", "MISSING"}):
            raise SystemExit(f"Review the evidence for unexpected or duplicate slot {slot}")
        samples[slot] = result

counts = Counter(samples.get(slot, "MISSING") for slot in expected)
availability = 100 * counts["PASS"] / len(expected)
print(f"Window UTC {start.isoformat()} to {end.isoformat()} (end exclusive)")
print(f"Eligible {len(expected)} | Success {counts['PASS']} | Failures {counts['FAIL']} | Missing {counts['MISSING']}")
print(f"Availability {availability:.2f}% | Target 99.0% | Met {'yes' if availability >= 99 else 'no'}")
PY
```

**Worked example.** Suppose 476 requests succeed, two time out, and two slots are missed. The result is **476 ÷ 480 × 100 = 99.17%**. The result meets the proposed 99.0% target, with **two request failures and two missing slots** reported separately. On a full operating day, **four** unsuccessful or missing slots can meet the target, while **five** bring the result below it. These are illustrative counts.

## Monitoring coverage

| Workload | Existing health check | Operator signal |
|---|---|---|
| **Frontend** | Nginx `/health/live` | Public home page and catalog reachability, frontend or ingress 5xx responses, and ready replica count. [Frontend routes](../services/frontend/nginx.conf) |
| **Users** | `/health/live` and `/health/ready` with a query to `users_db` | Ready replicas, database connectivity errors, and server-side sign-in failures. [Shared API health checks](../services/common/platform.py) |
| **Courses** | `/health/live` and `/health/ready` with a query to `courses_db` | Catalog probe failures or slow responses, ready replicas, and database errors. [Catalog API](../services/courses/main.py) |
| **Enrollments** | `/health/ready` checks `enrollment_db` and readiness of Users and Courses | Enrollment and progress request failures, repeated `outbox_retry` events, and sustained outbox growth. [Enrollments API](../services/enrollments/main.py) · [Outbox worker](../services/enrollments/outbox.py) |
| **Notifications** | `/health/live` and `/health/ready`; readiness requires an active consumer and a MongoDB ping | Repeated `consumer_retry` events, consumer readiness, and delayed notification delivery. [Notifications service](../services/notifications/server.js) |
| **PostgreSQL** | Kubernetes readiness uses `pg_isready` | Readiness failures, database connection errors, and PVC capacity. [PostgreSQL StatefulSet](../infra/helm/learnhub/templates/postgres.yaml) |
| **MongoDB** | Kubernetes readiness uses an authenticated ping to `notifications_db` | Ping or authentication failures, write errors, and PVC capacity. [MongoDB StatefulSet](../infra/helm/learnhub/templates/mongodb.yaml) |
| **RabbitMQ** | Kubernetes readiness checks the AMQP TCP port | AMQP connection failures, loss of the notification consumer, and sustained growth of `learnhub.notifications.v1` where queue telemetry is available. [RabbitMQ StatefulSet](../infra/helm/learnhub/templates/rabbitmq.yaml) · [Notification queue](../services/notifications/events.js) |

### Inspect the eight workloads on PROD

Run these commands from a PROD EC2 Session Manager shell with K3s access. The workload view should show the five application Deployments and three infrastructure StatefulSets. Compare **ready** replicas with **desired** replicas, record restart counts, and use pod events to identify the failing readiness probe.

```bash
k() { sudo k3s kubectl -n learnhub-prod "$@"; }
k get deployment,statefulset,pods,pvc
sudo k3s kubectl -n argocd get application learnhub-prod -o wide
k get events --sort-by=.lastTimestamp
k top pod --containers
```

#### Frontend and APIs

Use PROD ingress to check `/`, `/health/live`, and `/api/courses/catalog`. A healthy Nginx process can still serve a failing catalog response, so keep both the frontend and catalog results.

```bash
# Run from the monitor shell using the PROD_URL above.
for route in / /health/live /api/courses/catalog; do
  curl -sS --max-time 5 -o /dev/null \
    -w "$route %{http_code} %{time_total}s\n" "$PROD_URL$route"
done
```

For an internal API diagnosis, open one loopback-only port forward in a separate PROD EC2 shell. Use the relevant service URL from the table to check readiness. Stop the port forward after collecting the result. All four API Services use port **8000**. [Helm Service ports](../infra/helm/learnhub/templates/services.yaml)

```bash
sudo k3s kubectl -n learnhub-prod port-forward --address 127.0.0.1 svc/users 18001:8000
# In another PROD EC2 shell while the forward is running.
curl -si --max-time 5 http://127.0.0.1:18001/health/ready
```

| Service | Forward to open | Expected result and first diagnostic |
|---|---|---|
| **Users** | `svc/users 18001:8000` | **200** with ready status. If readiness fails, check pod events and PostgreSQL connectivity. |
| **Courses** | `svc/courses 18002:8000` | **200** with ready status. If the external catalog fails while readiness passes, check Courses logs, ready Service endpoints, and frontend routing. |
| **Enrollments** | `svc/enrollments 18003:8000` | **200** when PostgreSQL, Users, and Courses are reachable. Check both upstream readiness results and look for `outbox_retry` in the application logs. |
| **Notifications** | `svc/notifications 18004:8000` | **200** when the consumer is active and MongoDB responds. A reconnecting consumer returns **503**. Check for `consumer_retry`, `notification_retry`, and subsequent `consumer_connected` events. |

```bash
k logs deployment/enrollments --since=10m --timestamps
k logs deployment/notifications --since=10m --timestamps
```

Readiness checks and recent logs support diagnosis. Collect the learner availability SLI from the external catalog probe above.

#### PostgreSQL, MongoDB, and RabbitMQ

```bash
# PostgreSQL server readiness.
k exec postgres-0 -c postgres -- pg_isready -t 3

# Number of notification events waiting in the enrollment outbox.
k exec postgres-0 -c postgres -- sh -c '
  export PGPASSWORD="$POSTGRES_PASSWORD"
  exec psql -X -At -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" \
    -d enrollment_db -c "SELECT count(*) FROM outbox"
'

# MongoDB readiness using the same account as the Helm probe.
k exec mongodb-0 -c mongodb -- mongosh \
  'mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000' \
  --quiet --norc --eval '
    const target = db.getSiblingDB("notifications_db");
    target.auth("learnhub_notifications", process.env.NOTIFICATIONS_DB_PASSWORD);
    const result = target.runCommand({ping: 1});
    printjson(result);
    quit(result.ok === 1 ? 0 : 1);
  '

# RabbitMQ node health and state of notification deliveries.
k exec rabbitmq-0 -c rabbitmq -- rabbitmq-diagnostics -q ping
k exec rabbitmq-0 -c rabbitmq -- rabbitmqctl -q list_queues -p / \
  name messages_ready messages_unacknowledged consumers

# Check actual filesystem use at the PVC mount points.
k exec postgres-0 -c postgres -- df -P /var/lib/postgresql
k exec mongodb-0 -c mongodb -- df -P /data/db
k exec rabbitmq-0 -c rabbitmq -- df -P /var/lib/rabbitmq
```

| Signal | Healthy observation | Investigate when |
|---|---|---|
| **PostgreSQL and outbox** | `pg_isready` reports `accepting connections`. The outbox count returns to its normal range as events publish. | PostgreSQL rejects connections, the outbox count keeps rising, or logs show recurring `outbox_retry`. |
| **MongoDB** | Authenticated ping returns `ok: 1`. | Ping times out or authentication fails. Correlate with Notifications readiness and write errors. |
| **RabbitMQ** | Broker ping succeeds. The `learnhub.notifications.v1` queue has a consumer when Notifications is available, and pending deliveries drain. | Ready messages increase across observations, consumers fall to zero with messages waiting, or unacknowledged deliveries remain elevated. [RabbitMQ queue metrics](https://www.rabbitmq.com/docs/queues#determining-queue-length) |
| **Persistent storage** | All three claims are `Bound` and their mounted filesystems have room for writes. | Mount use rises toward the agreed threshold. Review both PVC state and filesystem usage. |

### Proposed alert rules

| Trigger | Alert details | Recovery check |
|---|---|---|
| **Three consecutive failed catalog probes** during operating hours | PROD catalog unavailable. Include the first failure time, latest status code or transport error, and probe path. | Two successive successful catalog probes. |
| **Three consecutive one-minute observations with zero ready replicas** for an expected running workload | Record the workload, namespace, first failure time, and latest readiness or scheduling event. | Desired replicas are ready for two observations. |
| **Three consecutive missing sample slots** | Report a probe coverage gap. Include the first missing slot and last recorded result so the operator can check the monitor and network. | The monitor resumes recording samples in the scheduled window. |
| **Five consecutive increases in the one-minute outbox or ready-message count**, or **three observations with waiting messages and zero consumers** | Include the queue or outbox name, counts, and latest consumer status. Treat these as initial thresholds for review against the measured baseline. | Backlog drains to its normal range and the consumer is available. |
| **PVC filesystem use is at least 80% for five minutes** | Include workload, mount path, usage percentage, and available space. Treat 80% as an initial warning threshold. | Usage drops below the agreed threshold. |

Show one health entry per workload in the operator dashboard and use the public catalog probe for the learner availability result. Keep PROD logs for **seven days** and include the service name, environment, and UTC timestamps in alert evidence. [BRD health, alerting, and retention requirements](01-brd.md)

### Triage sequence

1. Compare the external catalog result with the frontend liveness result. If both fail, check PROD EC2 state, the public origin, and ingress reachability first.
2. If frontend liveness passes and the catalog fails, check Courses readiness, its ready endpoints and logs, then PostgreSQL. A healthy frontend alone does not establish learner availability.
3. If the catalog passes and a dependency alert fires, follow the affected service path. For example, check Notifications readiness, RabbitMQ consumers, the enrollment outbox, and MongoDB ping for delayed notifications.
4. Record the first observed failure, affected workload, most recent evidence, and recovery time. Include the probe result after recovery so the operator can tie infrastructure health back to the learner-facing service.

## Checkpoint evidence

| Task | Evidence |
|---|---|
| **W3-S2-T1** | Attach or link this specification and record the agreed target, observation date, and reviewer. [#660800](https://redmine.bjitgroup.com/issues/660800) |
| **W3-S2-T2** | Show that the dashboard covers all eight workloads and that health checks and structured logs are available. [#660805](https://redmine.bjitgroup.com/issues/660805) |
| **W3-S2-T3** | Save a delivered alert and verification of service recovery after a controlled failure. [#660806](https://redmine.bjitgroup.com/issues/660806) |
| **W3-S2-T4** | Report the measured SLI, the exact window, success and failure counts, missing samples, and the result against the agreed SLO. [#660808](https://redmine.bjitgroup.com/issues/660808) |
