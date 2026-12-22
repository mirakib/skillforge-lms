"""Select changed or missing LearnHub images and assemble a digest-pinned release."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess


APPLICATIONS = ("frontend", "users", "courses", "enrollments", "notifications")
PYTHON_SERVICES = {"users", "courses", "enrollments"}
SERVICES = APPLICATIONS + ("postgres", "mongodb", "rabbitmq")
REGISTRY_PREFIX = "trainee-30255-learnhub-ecr"


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=60).strip()


def load_base(path):
    if not path.is_file():
        return None
    release = json.loads(path.read_text())
    if not re.fullmatch(r"[0-9a-f]{40}", release["source_commit"]):
        raise ValueError("The previous release has an invalid source commit.")
    validate(release)
    return release


def validate(release):
    account = os.environ["AWS_ACCOUNT_ID"]
    region = os.environ["AWS_REGION"]
    if not re.fullmatch(r"[0-9]{12}", account) or region != "ap-southeast-1":
        raise ValueError("Set the LearnHub AWS account ID and Singapore region.")
    if type(release["bootstrap_revision"]) is not int or release["bootstrap_revision"] < 1:
        raise ValueError("The PostgreSQL bootstrap revision must be a positive integer.")
    if set(release["images"]) != set(SERVICES):
        raise ValueError("The release must contain all eight image digests.")
    for name, image in release["images"].items():
        repository = f"{account}.dkr.ecr.{region}.amazonaws.com/{REGISTRY_PREFIX}-{name}"
        if not re.fullmatch(re.escape(repository) + r"@sha256:[0-9a-f]{64}", image):
            raise ValueError(f"Invalid ECR digest reference for {name}.")


def changed_services(base):
    if not base:
        return list(SERVICES), True

    source = base["source_commit"]
    if subprocess.run(["git", "merge-base", "--is-ancestor", source, "HEAD"], timeout=60).returncode:
        raise ValueError("The previous release is outside the selected commit's history.")
    paths = changed_paths(source)
    selected = select_services(paths)
    bootstrap_changed = "postgres" in selected or any(path.startswith("infra/helm/learnhub/") for path in paths)
    return selected, bootstrap_changed


def changed_paths(source):
    return git("diff", "--no-renames", "--name-only", "-z", source, "HEAD").split("\0")


def select_services(paths):
    selected = set()
    if {".dockerignore", "docker-compose.yml"}.intersection(paths):
        selected.update(SERVICES)
    if "infra/postgres/Dockerfile" in paths:
        selected.add("postgres")
    for path in paths:
        if path.startswith("services/common/"):
            selected.update(PYTHON_SERVICES)
        selected.update(service for service in APPLICATIONS if path.startswith(f"services/{service}/"))
    return [name for name in SERVICES if name in selected]


def missing_ecr_images(base, selected):
    if base is None:
        return []

    missing = []
    for service in SERVICES:
        if service in selected:
            continue
        repository_and_digest = base["images"][service].split("/", 1)[1]
        repository, digest = repository_and_digest.split("@")
        command = [
            "aws", "ecr", "batch-get-image",
            "--region", os.environ["AWS_REGION"],
            "--registry-id", os.environ["AWS_ACCOUNT_ID"],
            "--repository-name", repository,
            "--image-ids", f"imageDigest={digest}",
            "--output", "json",
            "--no-cli-pager",
        ]
        response = json.loads(subprocess.check_output(command, text=True, timeout=30))
        # ECR can return one row per tag for the same requested digest.
        digests = {image["imageId"]["imageDigest"] for image in response.get("images", [])}
        failures = [failure["failureCode"] for failure in response.get("failures", [])]
        if failures == ["ImageNotFound"] and not digests:
            missing.append(service)
        elif failures or digests != {digest}:
            detail = ", ".join(failures) or "unexpected image response"
            raise ValueError(f"Unable to verify {repository}@{digest} in ECR: {detail}")
    return missing


def assemble(base, image_dir, expected, revision):
    images = dict(base["images"]) if base else {}
    changed = {}
    for entry in image_dir.glob("image-*.json"):
        item = json.loads(entry.read_text())
        service = item["service"]
        if service in changed:
            raise ValueError(f"Duplicate image artifact for {service}.")
        changed[service] = item["image"]
    if set(changed) != set(expected):
        raise ValueError("Published digest artifacts do not match the selected services.")
    images.update(changed)
    release = {"source_commit": git("rev-parse", "HEAD"), "bootstrap_revision": revision, "images": images}
    validate(release)
    return release


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("detect")
    checks = modes.add_parser("checks")
    checks.add_argument("--before", default="")
    checks.add_argument("--include-infrastructure", action="store_true")
    verify = modes.add_parser("verify")
    verify.add_argument("release", type=Path)
    build = modes.add_parser("assemble")
    build.add_argument("--images", type=Path, required=True)
    build.add_argument("--selected", required=True)
    build.add_argument("--revision", type=int, required=True)
    build.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        if args.mode == "checks":
            source = args.before
            selected = SERVICES
            if re.fullmatch(r"[0-9a-f]{40}", source) and subprocess.run(
                ["git", "cat-file", "-e", f"{source}^{{commit}}"], capture_output=True, timeout=20
            ).returncode == 0:
                selected = select_services(changed_paths(source))
            print(json.dumps([name for name in selected if args.include_infrastructure or name in APPLICATIONS]))
            return
        if args.mode == "verify":
            release = load_base(args.release)
            if release is None:
                raise ValueError("The release manifest is missing.")
            missing = missing_ecr_images(release, [])
            if missing:
                raise ValueError(f"Release digests missing from ECR: {', '.join(missing)}")
            print("Verified all eight release digests in ECR.")
            return
        base = load_base(args.baseline)
        if args.mode == "detect":
            services, rotate_bootstrap = changed_services(base)
            missing = missing_ecr_images(base, services)
            print(json.dumps({
                "services": [name for name in SERVICES if name in services or name in missing],
                "changed_images": services,
                "missing_images": missing,
                "previous_revision": base["bootstrap_revision"] if base else 0,
                "rotate_bootstrap": rotate_bootstrap or "postgres" in missing,
                "baseline": base,
            }))
            return
        expected = json.loads(args.selected)
        release = assemble(base, args.images, expected, args.revision)
        args.output.write_text(json.dumps(release, indent=2) + "\n")
    except (KeyError, OSError, subprocess.SubprocessError, TypeError, ValueError) as error:
        parser.exit(1, f"Unable to prepare the LearnHub release: {error}\n")


if __name__ == "__main__":
    main()
