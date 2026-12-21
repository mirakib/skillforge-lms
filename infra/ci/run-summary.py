"""Write the LearnHub run summary from job outcomes and sanitized evidence."""

from collections import Counter
from dataclasses import dataclass
from html import escape
import json
import os
from pathlib import Path
import sys

from release import SERVICES


SEVERITIES = ("CRITICAL", "HIGH", "ERROR", "MEDIUM", "WARNING", "LOW", "INFO", "UNKNOWN")
STATUS = {"success": "Passed", "failure": "Failed", "cancelled": "Cancelled", "skipped": "Skipped"}


@dataclass(frozen=True)
class ArtifactLink:
    name: str
    url: str


def load(path, default):
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def cell(value):
    if isinstance(value, ArtifactLink):
        return f"[{cell(value.name)}]({value.url})" if value.url else cell(value.name)
    escaped = escape(str(value or "—"), quote=False).replace("|", "&#124;").replace("\n", " ")
    return escaped.replace("`", "&#96;").replace("[", "&#91;").replace("]", "&#93;")


def table(columns, rows):
    print("| " + " | ".join(columns) + " |")
    print("| " + " | ".join("---" for _ in columns) + " |")
    for row in rows:
        print("| " + " | ".join(cell(value) for value in row) + " |")
    print()


def status(value):
    return STATUS.get(value, "Unavailable")


def counts(findings):
    totals = Counter((item.get("severity") or "UNKNOWN").upper() for item in findings)
    order = SEVERITIES + tuple(sorted(set(totals) - set(SEVERITIES)))
    return ", ".join(f"{totals[key]} {key.lower()}" for key in order if totals[key]) or "0 findings"


def scan_result(outcome, findings, secrets=False):
    if outcome != "success":
        return "—"
    return f"{len(findings)} matches" if secrets else counts(findings)


def report(root, jobs):
    def outputs(job):
        return jobs.get(job, {}).get("outputs") or {}

    def job_status(job):
        return status(jobs.get(job, {}).get("result"))

    plan = outputs("plan")
    version = plan.get("version") or os.environ.get("RELEASE_VERSION")
    publish = plan.get("publish") == "true"
    manual = os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch"
    mode = os.environ["MODE"]
    selected = json.loads(plan.get("services") or "[]")
    changed = set(json.loads(plan.get("changed_images") or "[]"))
    missing = set(json.loads(plan.get("missing_images") or "[]"))
    baseline = json.loads(plan.get("baseline") or "null") or {}
    release_dir = root / "learnhub-published-release"
    release = load(release_dir / "release.json", {})
    held = outputs("containers").get("held") == "true"
    scans = json.loads(plan.get("scans") or "{}")
    targets = {target: json.loads(outputs(target).get("status") or "{}") for target in ("dev", "prod")}
    recovered = [name.upper() for name, result in targets.items() if result.get("recovery") == "success"]
    release_ready = job_status("release") == "Passed"

    if held:
        outcome = "Held for security review"
    elif recovered:
        outcome = f"Rolled back and verified in {', '.join(recovered)}"
    elif any(job_status(job) == "Failed" for job in jobs):
        outcome = "Pipeline failed"
    elif any(job_status(job) == "Cancelled" for job in jobs):
        outcome = "Pipeline cancelled"
    elif mode == "abort" and job_status("plan") == "Passed":
        outcome = "Publishing aborted by the repository owner"
    elif targets["prod"].get("verification") == "success":
        outcome = "Published and verified in DEV and PROD"
    elif targets["dev"].get("verification") == "success":
        outcome = "Published and verified in DEV"
    elif release_ready:
        outcome = "Published and verified in ECR"
    elif not manual:
        outcome = "CI checks completed"
    else:
        outcome = "Release verification incomplete"

    print("# LearnHub pipeline summary\n")
    print(f"**Outcome:** {cell(outcome)}\n")
    table(("Run detail", "Value"), (
        ("Trigger", f"{os.environ['GITHUB_EVENT_NAME']} by {os.environ['GITHUB_ACTOR']}"),
        ("Source commit", os.environ["GITHUB_SHA"]),
        ("Mode / destination", f"{mode} / {os.environ['DEPLOYMENT']}" if manual else "CI checks"),
        ("Requested version", version),
        ("Verified Git tag", release.get("release_tag") if release_ready else None),
        ("Baseline version", baseline.get("release_tag")),
        ("Affected services", ", ".join(sorted(changed)) or "None selected"),
        ("ECR digests to restore", ", ".join(sorted(missing)) if publish else None),
        ("Image build plan", ", ".join(selected) or "None selected"),
        ("Enabled scans", ", ".join(name for name, enabled in scans.items() if enabled)),
    ))

    print("## Tests and security\n")
    print(f"Service check job: **{job_status('tests')}**.\n")
    service_jobs = root / "service-jobs.jsonl"
    if service_jobs.is_file() and service_jobs.stat().st_size:
        checks = (json.loads(line) for line in service_jobs.read_text(encoding="utf-8").splitlines())
        table(("Service check", "Result"), ((row["name"], status(row.get("conclusion"))) for row in checks))

    source = root / "learnhub-source-security"
    images = root / "learnhub-image-checks"
    image_reports = images / "reports" if (images / "reports").is_dir() else images
    source_outcomes = load(source / "status.json", {})
    image_outcomes = load(image_reports / "status.json", {})
    dependencies, semgrep, secrets = (load(source / f"{name}.json", []) for name in ("dependency", "source", "secret"))
    image_findings = {name: load(image_reports / f"scan-{name}.json", None) for name in SERVICES}
    image_scan = image_outcomes.get("scan")
    scanned = {name: findings for name, findings in image_findings.items() if findings is not None}
    rows = [
        ("Trivy dependencies", status(source_outcomes.get("dependency")), "Application dependencies",
         scan_result(source_outcomes.get("dependency"), dependencies)),
        ("Semgrep", status(source_outcomes.get("source")), "Application source",
         scan_result(source_outcomes.get("source"), semgrep)),
        ("Gitleaks", status(source_outcomes.get("secret")), "Git history",
         scan_result(source_outcomes.get("secret"), secrets, secrets=True)),
        ("Trivy images", status(image_scan), f"{len(scanned)} images with reports",
         counts([finding for report in scanned.values() for finding in report]) if scanned else "—"),
    ]
    table(("Scanner", "Result", "Coverage", "Findings"), rows)
    if (os.environ["GITHUB_EVENT_NAME"] == "pull_request" and os.environ.get("TRUSTED_PR") == "false"
            and selected and not image_outcomes):
        print("Image scans skipped for the fork PR because the protected image registry credentials are required.\n")

    review_run = os.environ.get("REVIEW_RUN") or (os.environ["GITHUB_RUN_ID"] if held else "")
    if review_run:
        print(f"Security review run: `{cell(review_run)}`.\n")
    if held:
        review = next(iter(sorted(root.glob("learnhub-review-*/review.json"))), None)
        if review:
            print(f"Findings covered by the release decision: **{len(load(review, {}).get('findings', []))}**.\n")

    detail = []
    for kind, findings in (("Dependency", dependencies), ("Source", semgrep), ("Secret", secrets)):
        detail.extend((kind, finding.get("target"), finding) for finding in findings)
    for name, findings in scanned.items():
        detail.extend(("Image", name, finding) for finding in findings)
    if detail:
        priority = {name: index for index, name in enumerate(SEVERITIES)}
        detail.sort(key=lambda row: (priority.get((row[2].get("severity") or "UNKNOWN").upper(), 99), row[0], row[1] or ""))
        table(("Scan", "Workload or path", "Finding", "Severity", "Package / fix"), (
            (kind, target, finding.get("id"), finding.get("severity") or ("Secret match" if kind == "Secret" else "Unknown"),
             " → ".join(filter(None, (" ".join(filter(None, (finding.get("package"), finding.get("installed")))),
                                      finding.get("fixed")))))
            for kind, target, finding in detail[:40]
        ))
        if len(detail) > 40:
            print(f"Showing 40 of {len(detail)} findings. The reports contain the full list.\n")

    if publish or selected:
        print("## Images and SBOMs\n")
        registry_images = release.get("images", {})
        image_rows = []
        for name in SERVICES if publish else selected:
            candidate = load(image_reports / f"image-{name}.json", {})
            reference = registry_images.get(name) or (baseline.get("images", {}).get(name) if name not in selected else "")
            identity = reference or (f"Candidate config ID {candidate['image_id']}" if candidate.get("image_id") else None)
            action = "Reused from baseline" if name not in selected else candidate.get("action", "Build or pull pending")
            if name in missing:
                action += " · baseline digest missing"
            filename = f"{name}.cdx.json"
            release_sbom = (release_dir / "sbom" / filename).is_file()
            candidate_sbom = any((folder / filename).is_file() for folder in (images / "sbom", images))
            sbom = None
            if release_sbom:
                sbom = ArtifactLink(filename, outputs("release").get("artifact_url", ""))
            elif candidate_sbom:
                sbom = ArtifactLink(filename, outputs("containers").get("report_url", ""))
            image_rows.append((name, action, identity, sbom, counts(scanned[name]) if name in scanned else "—"))
        table(("Workload", "Action", "Verified ECR reference or local candidate ID", "SBOM", "Image findings"), image_rows)

    if manual and any(targets.values()):
        print("## Deployment verification\n")
        deployment_rows = []
        for target, result in targets.items():
            verified = result.get("verification") == "success"
            recovered_target = result.get("recovery") == "success"
            deployment_rows.append((target.upper(), status(result.get("preflight")), status(result.get("promotion")),
                                    "Synced and Healthy · 8 images matched · smoke passed" if verified else status(result.get("verification")),
                                    result.get("revision"), result.get("previous_version"), status(result.get("rollback")),
                                    f"{result.get('restored_version')} · {result.get('restored_revision')} · smoke passed"
                                    if recovered_target else status(result.get("recovery"))))
        table(("Environment", "Reachability", "Git update", "Argo and smoke", "Verified revision",
               "Recovery point", "Git rollback", "Recovery verification"), deployment_rows)
        if all(item.get("verification") == "success" for item in targets.values()):
            print("DEV and PROD verified all eight image digests against the same release manifest.\n")

    print("## Evidence\n")
    artifacts = (("Source security reports", "security", "report_url"), ("Image scans and candidate SBOMs", "containers", "report_url"),
                 ("Held release findings", "containers", "review_url"), ("Owner decision", "plan", "decision_url"),
                 ("Verified release manifest and eight SBOMs", "release", "artifact_url"))
    for label, job, key in artifacts:
        if url := outputs(job).get(key):
            print(f"- [{label}]({url})")
    print(f"- [Workflow run and job logs]({os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']})")


if __name__ == "__main__":
    import contextlib
    import io

    summary = io.StringIO()
    with contextlib.redirect_stdout(summary):
        report(Path(sys.argv[1]), json.loads(os.environ["RUN_RESULTS"]))
    text = summary.getvalue()
    print(text, end="")
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as output:
        output.write(text)
