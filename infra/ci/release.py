"""Select changed LearnHub images and assemble a complete, digest-pinned release."""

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
    paths = git("diff", "--no-renames", "--name-only", "-z", source, "HEAD").split("\0")
    selected = set()
    if {".dockerignore", "docker-compose.yml"}.intersection(paths):
        selected.update(SERVICES)
    for path in paths:
        if path.startswith("services/common/"):
            selected.update(PYTHON_SERVICES)
        selected.update(service for service in APPLICATIONS if path.startswith(f"services/{service}/"))
    bootstrap_changed = "postgres" in selected or any(path.startswith("infra/helm/learnhub/") for path in paths)
    return [name for name in SERVICES if name in selected], bootstrap_changed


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
    legacy = modes.add_parser("import-publish-artifact")
    legacy.add_argument("artifact", type=Path)
    legacy.add_argument("source_commit")
    build = modes.add_parser("assemble")
    build.add_argument("--images", type=Path, required=True)
    build.add_argument("--selected", required=True)
    build.add_argument("--revision", type=int, required=True)
    build.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        if args.mode == "import-publish-artifact":
            # The retired publisher generated this plain YAML layout.
            images = dict(re.findall(r"^  ([a-z]+): ([^\s]+@sha256:[0-9a-f]{64})$",
                                     args.artifact.read_text(), re.MULTILINE))
            release = {"source_commit": args.source_commit, "bootstrap_revision": 1, "images": images}
            validate(release)
            args.baseline.write_text(json.dumps(release) + "\n")
            return
        base = load_base(args.baseline)
        if args.mode == "detect":
            services, rotate_bootstrap = changed_services(base)
            print(json.dumps({
                "services": services,
                "previous_revision": base["bootstrap_revision"] if base else 0,
                "rotate_bootstrap": rotate_bootstrap,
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
