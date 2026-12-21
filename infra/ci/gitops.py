#!/usr/bin/env python3
"""Promote verified LearnHub releases through the Git files watched by Argo CD."""

import argparse
import base64
from ipaddress import IPv4Address, ip_address
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from release import SERVICES, validate


COURSES_DRILL_PATH = "/health/learnhub-rollback-drill"


def github(path, payload=None, missing_ok=False):
    request = Request(
        f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/"
        f"{os.environ['GITHUB_REPOSITORY']}/{path}",
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                 "Accept": "application/vnd.github+json", "Content-Type": "application/json"},
        data=json.dumps(payload).encode() if payload is not None else None,
        method="PUT" if payload is not None else "GET",
    )
    try:
        with urlopen(request, timeout=25) as response:
            return json.load(response)
    except HTTPError as error:
        if missing_ok and error.code == 404:
            return None
        raise ValueError(f"GitHub returned HTTP {error.code} for {path}.") from None


def kubectl(*arguments):
    command = ["k3s", "kubectl"] if shutil.which("k3s") else ["kubectl"]
    return json.loads(subprocess.check_output(
        [*command, "--request-timeout=10s", *arguments, "-o", "json"], timeout=15,
    ))


def namespace(target):
    return "learnhub-dev" if target == "dev" else "learnhub-prod"


def release_path(target):
    return f"contents/infra/gitops/releases/{target}.json"


def read_file(target):
    return github(f"{release_path(target)}?ref=main", missing_ok=True)


def write_file(target, content, message, expected):
    payload = {"branch": "main", "message": message, "content": content}
    if expected:
        payload["sha"] = expected
    response = github(release_path(target), payload)
    print(f"Updated {target} desired state in Git commit {response['commit']['sha']}.")
    return response["content"]["sha"]


def read_blob(sha):
    return github(f"git/blobs/{sha}")["content"]


def output(name, value):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        print(f"{name}={value}", file=stream)


def workloads(target):
    return kubectl("-n", namespace(target), "get", "deployment,statefulset",
                   "-l", "app.kubernetes.io/name=learnhub")["items"]


def healthy(target, release):
    application = kubectl("-n", "argocd", "get", "application", namespace(target))
    annotations = application["metadata"].get("annotations", {})
    if annotations.get("learnhub.io/deployment") != release["deployment"]:
        return False
    status = application.get("status", {})
    sync = status.get("sync", {})
    if sync.get("revision") != release["chart_revision"] or sync.get("status") != "Synced":
        return False
    if status.get("health", {}).get("status") != "Healthy":
        return False
    items = workloads(target)
    images = {item["metadata"]["name"]: item["spec"]["template"]["spec"]["containers"][0]["image"]
              for item in items}
    if images != release["values"]["images"]:
        return False
    for item in items:
        spec, status = item["spec"], item.get("status", {})
        replicas = spec.get("replicas", 1)
        if status.get("observedGeneration", 0) < item["metadata"]["generation"]:
            return False
        if status.get("readyReplicas", 0) != replicas or status.get("updatedReplicas", 0) != replicas:
            return False
    return True


def probe(*paths, reachability_only=False):
    base = os.environ["LEARNHUB_URL"].rstrip("/")
    url = urlsplit(base)
    if url.scheme not in ("http", "https") or not url.hostname or url.username or url.path or url.query or url.fragment:
        raise ValueError("Set LEARNHUB_URL to the environment ingress origin.")
    for path in paths:
        arguments = ["curl", "--silent", "--show-error", "--output", "/dev/null",
                     "--connect-timeout", "5", "--max-time", "10", "--retry", "3",
                     "--retry-max-time", "25"]
        if not reachability_only:
            arguments.append("--fail")
        subprocess.run([*arguments, base + path], check=True, timeout=40)


def deployment_url(target):
    configured_url = os.environ.get("LEARNHUB_URL", "")
    if target != "production":
        return configured_url

    hostname = urlsplit(configured_url).hostname
    if hostname and not hostname.endswith((".compute.amazonaws.com", ".compute-1.amazonaws.com")):
        try:
            ip_address(hostname)
        except ValueError:
            return configured_url

    instance_id = os.environ.get("PROD_INSTANCE_ID", "")
    if not re.fullmatch(r"i-[0-9a-f]{17}", instance_id):
        raise ValueError("Set PROD_INSTANCE_ID in the production GitHub environment.")
    operator = os.environ.get("PROD_AWS_AUTH_USER", "")
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*", operator):
        raise ValueError("Set PROD_AWS_AUTH_USER to the runner host's AWS operator account.")
    instances = json.loads(subprocess.check_output(
        ["sudo", "-n", "-H", "-u", operator, "--", "/usr/local/sbin/learnhub-prod-public-endpoint"],
        timeout=30,
    ))
    address = next((item["address"] for item in instances if item["instance_id"] == instance_id), None)
    if not address or not IPv4Address(address).is_global:
        raise ValueError(f"PROD instance {instance_id} must be running with a public IPv4 address.")
    return f"http://{address}"


def preflight(target):
    if target == "dev" and not os.environ.get("DEMO_PASSWORD"):
        raise ValueError("Configure the DEV environment DEMO_PASSWORD before deploying.")
    os.environ["LEARNHUB_URL"] = deployment_url(target)
    if target == "production":
        print(f"PROD ingress for this run: {os.environ['LEARNHUB_URL']}")
    kubectl("-n", "argocd", "get", "applicationset", namespace(target))
    existing = read_file(target)
    previous_version = ""
    if existing:
        previous = json.loads(base64.b64decode(existing["content"]))
        if not healthy(target, previous):
            raise ValueError(f"The current {target} Git release must be healthy before promotion.")
        previous_version = previous["release_tag"]
    elif workloads(target):
        raise ValueError(f"Record and verify the running {target} release in Git before promotion.")
    else:
        print(f"First {target} release. This environment has no prior release to restore.")
    if existing:
        smoke(target)
    else:
        probe("/health/live", reachability_only=True)
    if target == "dev" and os.environ.get("PREFLIGHT_ONLY") != "true":
        account = os.environ["AWS_ACCOUNT_ID"]
        region = os.environ["AWS_REGION"]
        if not account.isdecimal() or len(account) != 12 or region != "ap-southeast-1":
            raise ValueError("Set the LearnHub AWS account ID and region.")
        subprocess.run(["bash", "infra/dev/deploy-release.sh", "refresh-pull",
                        f"{account}.dkr.ecr.{region}.amazonaws.com"], check=True, timeout=75)
    output("previous", existing["sha"] if existing else "")
    output("previous_version", previous_version)
    output("url", os.environ["LEARNHUB_URL"])


def promote(target, manifest):
    validate(manifest)
    if manifest["source_commit"] != os.environ["GITHUB_SHA"]:
        raise ValueError("The verified release must belong to this run's source commit.")
    expected = os.environ["PREVIOUS"]
    existing = read_file(target)
    if (existing["sha"] if existing else "") != expected:
        raise ValueError(f"The {target} release changed after the cluster preflight.")
    previous = json.loads(base64.b64decode(existing["content"])) if existing else None
    if previous and previous["chart_revision"] != manifest["source_commit"]:
        comparison = github(f"compare/{previous['chart_revision']}...{manifest['source_commit']}")
        if comparison["status"] != "ahead":
            raise ValueError(f"The candidate source is older than or diverges from {target}.")
    values = dict(previous["values"]) if previous else {
        "ingress": {"enabled": True},
        "imagePullPolicy": "IfNotPresent",
        "imagePullSecrets": {"application": [], "infrastructure": []},
    }
    if target == "dev":
        pull = [{"name": "learnhub-ecr-pull"}]
        values.update(imagePullSecrets={"application": pull, "infrastructure": pull})
    if not previous and target == "production":
        url = urlsplit(os.environ["LEARNHUB_URL"])
        if url.scheme == "https":
            values["ingress"].update(host=url.hostname, tlsSecretName="learnhub-tls")
    values.update(images=manifest["images"], bootstrap={"enabled": True, "revision": manifest["bootstrap_revision"]})
    if os.environ.get("REHEARSE") == "true" and (
        not previous or (previous["chart_revision"] == manifest["source_commit"] and previous["values"] == values)
    ):
        raise ValueError("Rehearsal needs a verified DEV baseline and a different candidate release.")
    future = {"deployment": f"{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}",
              "chart_revision": manifest["source_commit"], "release_tag": manifest["release_tag"],
              "values": values}
    content = base64.b64encode((json.dumps(future, indent=2) + "\n").encode()).decode()
    output("candidate", write_file(target, content, f"Deploy LearnHub {manifest['release_tag']} to {target}", expected))


def rehearse_prod(target):
    if target != "production":
        raise ValueError("The Courses readiness drill requires the production target.")
    previous = read_file(target)
    dev = read_file("dev")
    if not previous or previous["sha"] != os.environ["PREVIOUS"]:
        raise ValueError("The healthy PROD recovery point changed after preflight.")
    if not dev or dev["sha"] != os.environ["VERIFIED_DEV_RECORD"]:
        raise ValueError("The DEV baseline changed after verification.")

    baseline = json.loads(base64.b64decode(previous["content"]))
    verified_dev = json.loads(base64.b64decode(dev["content"]))
    if baseline["values"]["images"] != verified_dev["values"]["images"]:
        raise ValueError("The drill requires the same eight verified image digests in DEV and PROD.")

    values = baseline["values"]
    rollouts = values.setdefault("rollouts", {})
    courses = rollouts.setdefault("courses", {})
    courses["rollingUpdate"] = {"maxSurge": 1, "maxUnavailable": 0}
    courses["readinessPath"] = COURSES_DRILL_PATH
    baseline["chart_revision"] = verified_dev["chart_revision"]
    baseline["deployment"] = f"{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}"
    content = base64.b64encode((json.dumps(baseline, indent=2) + "\n").encode()).decode()
    output("candidate", write_file(target, content, "Rehearse LearnHub PROD Courses readiness failure", previous["sha"]))


def smoke(target):
    probe("/", "/health/live", "/api/courses/catalog")
    if target == "dev":
        subprocess.run(["python3", "tests/smoke.py"], check=True, timeout=180)


def verify_prod_rehearsal(target, sha):
    if target != "production":
        raise ValueError("PROD rehearsal verification requires the production target.")
    deadline = time.monotonic() + 180
    stalled_since = None
    while time.monotonic() < deadline:
        if (read_file(target) or {}).get("sha") != sha:
            raise ValueError("The PROD desired record changed during the readiness drill.")
        try:
            courses = next(item for item in workloads(target) if item["metadata"]["name"] == "courses")
        except (StopIteration, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            time.sleep(5)
            continue
        spec, state = courses["spec"], courses.get("status", {})
        path = spec["template"]["spec"]["containers"][0]["readinessProbe"]["httpGet"]["path"]
        if path == COURSES_DRILL_PATH and state.get("observedGeneration", 0) >= courses["metadata"]["generation"]:
            replicas = state.get("replicas", 0)
            updated = state.get("updatedReplicas", 0)
            ready = state.get("readyReplicas", 0)
            available = state.get("availableReplicas", 0)
            print(f"Courses rollout: {replicas=} {updated=} {ready=} {available=} readiness_path={path}", flush=True)
            if available < 1:
                raise ValueError("PROD Courses lost availability. Triggering immediate Git rollback.")
            if replicas == 2 and updated == 1 and ready == 1:
                stalled_since = stalled_since if stalled_since is not None else time.monotonic()
                if time.monotonic() - stalled_since >= 35:
                    raise ValueError("PROD Courses candidate stayed unready while the previous replica served. Triggering Git rollback.")
            else:
                stalled_since = None
        time.sleep(5)
    raise ValueError("The expected PROD readiness failure was not confirmed before the deadline. Restoring the recovery point.")


def verify(target, sha):
    if os.environ.get("PROD_REHEARSAL") == "true":
        verify_prod_rehearsal(target, sha)
    release = json.loads(base64.b64decode(read_blob(sha)))
    deadline = time.monotonic() + 15 * 60
    while time.monotonic() < deadline:
        current = read_file(target)
        if not current or current["sha"] != sha:
            raise ValueError(f"The {target} desired release changed during verification.")
        try:
            if healthy(target, release):
                break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        time.sleep(10)
    else:
        raise ValueError(f"Argo CD did not sync a healthy {target} release before the deadline.")
    smoke(target)
    if (read_file(target) or {}).get("sha") != sha:
        raise ValueError(f"The {target} release changed during smoke verification.")
    if os.environ.get("REHEARSE") == "true":
        raise ValueError("DEV rehearsal reached the candidate successfully. Triggering Git rollback.")
    output("verified_version", release["release_tag"])
    output("verified_revision", release["chart_revision"])
    print(f"Verified {target} release {release['release_tag']} and its smoke checks.")


def rollback(target):
    previous, candidate = os.environ["PREVIOUS"], os.environ["CANDIDATE"]
    if not previous:
        raise ValueError(f"The first {target} release failed. There is no prior release to restore.")
    current = read_file(target)
    if current and current["sha"] == previous:
        print(f"The previous {target} release is already restored in Git.")
        return
    if not current or current["sha"] != candidate:
        raise ValueError(f"The {target} release changed since this rollout. Recovery stopped.")
    write_file(target, read_blob(previous), f"Restore previous LearnHub release in {target}", candidate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "promote", "rehearse-prod", "verify", "rollback"))
    parser.add_argument("target", choices=("dev", "production"))
    parser.add_argument("argument", nargs="?")
    args = parser.parse_args()
    if args.action in ("preflight", "verify"):
        os.environ.setdefault("KUBECONFIG", str(Path.home() / ".kube" / namespace(args.target)))
    try:
        if args.action == "promote":
            promote(args.target, json.loads(Path(args.argument).read_text(encoding="utf-8")))
        elif args.action == "rehearse-prod":
            rehearse_prod(args.target)
        elif args.action == "verify":
            verify(args.target, args.argument)
        elif args.action == "preflight":
            preflight(args.target)
        else:
            rollback(args.target)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"LearnHub deployment {args.action} failed. {error}\n")


if __name__ == "__main__":
    main()
