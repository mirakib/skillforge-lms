#!/usr/bin/env python3
"""Deploy an immutable LearnHub release bundle on the PROD K3s node."""

import argparse
import base64
import fcntl
import hashlib
import hmac
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile


NAMESPACE = "learnhub-prod"
RELEASE = "learnhub"
KUBECONFIG = "/etc/rancher/k3s/k3s.yaml"
BOOTSTRAP_CONFIG = Path("/etc/learnhub/bootstrap.json")
MAX_BUNDLE_BYTES = 8 * 1024 * 1024
SECRET_KEYS = {
    "jwt_secret": ("learnhub-auth", "jwt-secret"),
    "postgres_admin_password": ("learnhub-postgres-admin", "password"),
    "users_db_password": ("learnhub-users-db", "password"),
    "courses_db_password": ("learnhub-courses-db", "password"),
    "enrollments_db_password": ("learnhub-enrollments-db", "password"),
    "mongo_admin_password": ("learnhub-mongo-admin", "password"),
    "notifications_db_password": ("learnhub-notifications-db", "password"),
    "amqp_password": ("learnhub-broker", "password"),
}


def run(*args, capture=False, input_text=None, timeout=60, secret_input=False):
    result = subprocess.run(
        args, input=input_text, text=True, stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.DEVNULL if secret_input else None, check=True, timeout=timeout,
    )
    return result.stdout


def aws(region, *args, timeout=60):
    return json.loads(run(
        "aws", "--region", region, "--no-cli-pager", "--output", "json", *args,
        capture=True, timeout=timeout,
    ))


def kubectl(*args, **kwargs):
    return run("k3s", "kubectl", "--kubeconfig", KUBECONFIG, "-n", NAMESPACE, *args, **kwargs)


def download_bundle(region, bucket, args, directory):
    if not re.fullmatch(r"releases/[a-f0-9]{40}/learnhub\.tar\.gz", args.release_key):
        raise ValueError("Release key must identify a commit under releases/.")
    if not re.fullmatch(r"[-A-Za-z0-9._+/=]{1,1024}", args.version_id) or args.version_id == "null":
        raise ValueError("Specify an actual S3 object version ID.")
    if not re.fullmatch(r"[a-f0-9]{64}", args.sha256):
        raise ValueError("Specify the SHA-256 of the uploaded release bundle.")

    source = ("--bucket", bucket, "--key", args.release_key, "--version-id", args.version_id)
    metadata = aws(region, "s3api", "head-object", *source)
    if not 0 < metadata["ContentLength"] <= MAX_BUNDLE_BYTES:
        raise ValueError("The release bundle must be smaller than 8 MiB.")
    bundle = directory / "release.tar.gz"
    aws(region, "s3api", "get-object", *source, str(bundle), timeout=120)
    with bundle.open("rb") as contents:
        downloaded_sha256 = hashlib.file_digest(contents, "sha256").hexdigest()
    if not hmac.compare_digest(downloaded_sha256, args.sha256):
        raise ValueError("The release bundle checksum does not match.")

    with tarfile.open(bundle, "r:gz") as archive:
        chart = read_member(archive, "learnhub-chart.tgz", MAX_BUNDLE_BYTES)
        manifest = json.loads(read_member(archive, "release.json", 64 * 1024))
    chart_path = directory / "learnhub-chart.tgz"
    chart_path.write_bytes(chart)
    return chart_path, manifest


def read_member(archive, name, limit):
    member = archive.getmember(name)
    if not member.isfile() or not 0 < member.size <= limit:
        raise ValueError(f"Invalid release bundle member {name}.")
    with archive.extractfile(member) as contents:
        return contents.read(limit + 1)


def build_values(config, manifest):
    images = manifest.get("images", {})
    if set(images) != set(config["image_repos"]):
        raise ValueError("The release must include digests for all eight configured images.")
    for name, repository in config["image_repos"].items():
        digest_ref = re.escape(repository) + r"@sha256:[a-f0-9]{64}"
        if not isinstance(images[name], str) or not re.fullmatch(digest_ref, images[name]):
            raise ValueError(f"{name} must reference a digest in its configured ECR repository.")

    revision = manifest.get("bootstrap_revision", 1)
    if type(revision) is not int or revision < 1:
        raise ValueError("bootstrap_revision must be a positive integer.")

    host = config["ingress_host"] or ""
    return {
        "images": images,
        "imagePullPolicy": "IfNotPresent",
        "imagePullSecrets": {"application": [], "infrastructure": []},
        "storage": {"className": "learnhub-local-retain"},
        "demo": {"enabled": False},
        "bootstrap": {"enabled": True, "revision": revision},
        "ingress": {"enabled": bool(host), "host": host, "tlsSecretName": "learnhub-tls" if host else ""},
    }


def apply_secrets(region, config):
    mapping = {**SECRET_KEYS}
    if config["ingress_host"]:
        mapping.update({
            "tls_certificate": ("learnhub-tls", "tls.crt"),
            "tls_private_key": ("learnhub-tls", "tls.key"),
        })
    names = config["secrets"]
    result = aws(region, "ssm", "get-parameters", "--with-decryption", "--names", *names.values())
    parameters = {item["Name"]: item["Value"] for item in result["Parameters"] if item["Type"] == "SecureString"}
    missing = [key for key in mapping if not parameters.get(names[key])]
    if missing:
        raise ValueError(f"Missing SecureString parameters: {', '.join(missing)}.")
    if len(parameters[names["jwt_secret"]].encode()) < 32:
        raise ValueError("The JWT signing key must be at least 32 bytes.")

    secrets = {}
    for key, (name, secret_key) in mapping.items():
        secrets.setdefault(name, {})[secret_key] = base64.b64encode(parameters[names[key]].encode()).decode()
    items = [{
        "apiVersion": "v1",
        "kind": "Secret",
        "metadata": {"name": name, "namespace": NAMESPACE},
        "type": "kubernetes.io/tls" if name == "learnhub-tls" else "Opaque",
        "data": entries,
    } for name, entries in secrets.items()]
    kubectl(
        "apply", "--server-side", "--field-manager=learnhub-deploy", "-f", "-",
        input_text=json.dumps({"apiVersion": "v1", "kind": "List", "items": items}),
        capture=True, secret_input=True,
    )


def verify_routes(config, node_name):
    if config["ingress_host"]:
        host = config["ingress_host"]
        address = kubectl("get", "node", node_name, "-o",
                          'jsonpath={.status.addresses[?(@.type=="InternalIP")].address}', capture=True).strip()
        base_url = f"https://{host}"
        resolve = ["--resolve", f"{host}:443:{address}"]
    else:
        address = kubectl("get", "svc/frontend", "-o", "jsonpath={.spec.clusterIP}", capture=True).strip()
        base_url = f"http://{address}:8080"
        resolve = []
    for path in ("/", "/health/live", "/api/courses/catalog"):
        run("curl", "--fail", "--silent", "--show-error", "--output", "/dev/null",
            "--noproxy", "*", "--connect-timeout", "5", "--max-time", "10",
            "--retry", "5", "--retry-all-errors", "--retry-max-time", "40", *resolve, base_url + path)


def load_config():
    run("cloud-init", "status", "--wait", timeout=900)
    bootstrap = json.loads(BOOTSTRAP_CONFIG.read_text())
    region = bootstrap["region"]
    settings = aws(region, "ssm", "get-parameter", "--name", bootstrap["deployment_parameter"])
    return bootstrap, json.loads(settings["Parameter"]["Value"])


def deploy(args):
    bootstrap, config = load_config()
    region = bootstrap["region"]

    with tempfile.TemporaryDirectory(prefix="learnhub-release-") as temporary_directory:
        directory = Path(temporary_directory)
        chart, manifest = download_bundle(region, config["release_bucket"], args, directory)
        values_file = directory / "prod-values.json"
        values_file.write_text(json.dumps(build_values(config, manifest)))
        apply_secrets(region, config)
        run("helm", "upgrade", "--install", RELEASE, str(chart), "--kubeconfig", KUBECONFIG,
            "--namespace", NAMESPACE, "--reset-values", "--values", str(values_file), "--wait", "--wait-for-jobs",
            "--rollback-on-failure", "--timeout", "10m", timeout=1300)
    verify_routes(config, bootstrap["node_name"])
    print("LearnHub PROD UI, liveness and catalog checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-secrets", action="store_true",
                        help="Load application Secrets for deployment through Argo CD.")
    parser.add_argument("release_key", nargs="?")
    parser.add_argument("version_id", nargs="?")
    parser.add_argument("sha256", nargs="?")
    args = parser.parse_args()
    release_args = (args.release_key, args.version_id, args.sha256)
    if args.prepare_secrets and any(release_args):
        parser.error("Use --prepare-secrets by itself.")
    if not args.prepare_secrets and not all(release_args):
        parser.error("Supply a release key, version ID, and checksum.")
    try:
        with Path("/run/lock/learnhub-deploy.lock").open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SystemExit("Another LearnHub deployment is already running.") from None
            if args.prepare_secrets:
                bootstrap, config = load_config()
                apply_secrets(bootstrap["region"], config)
                print("LearnHub PROD application Secrets are ready.")
            else:
                deploy(args)
    except (OSError, KeyError, TypeError, ValueError, tarfile.TarError, subprocess.SubprocessError) as error:
        raise SystemExit(f"LearnHub deployment failed. {error}") from None


if __name__ == "__main__":
    main()
