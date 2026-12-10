#!/usr/bin/env python3
"""Create missing LearnHub PROD SecureString parameters without rotating existing values."""

import argparse
import json
from pathlib import Path
import secrets
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", default="ap-southeast-1")
    parser.add_argument("--config-parameter", default="/trainee-30255/learnhub/deployment/config")
    parser.add_argument("--tls-certificate", type=Path)
    parser.add_argument("--tls-private-key", type=Path)
    args = parser.parse_args()

    aws = ["aws", "--region", args.region, "--no-cli-pager", "--output", "json", "ssm"]
    response = subprocess.run(
        [*aws, "get-parameter", "--name", args.config_parameter],
        check=True, capture_output=True, text=True, timeout=60,
    )
    config = json.loads(json.loads(response.stdout)["Parameter"]["Value"])
    owner, project, *_ = args.config_parameter.strip("/").split("/")
    common_tags = {
        "Owner": owner,
        "Project": project,
        "Environment": "prod",
        "CostCenter": "bjit-academy-ysd6-devops-cloud-final-project",
    }

    tls_inputs = {"tls_certificate": args.tls_certificate, "tls_private_key": args.tls_private_key}
    if bool(args.tls_certificate) != bool(args.tls_private_key):
        parser.error("Supply both TLS file paths together.")
    for key, name in config["secrets"].items():
        if key in tls_inputs and not tls_inputs[key]:
            continue  # An operator may have already provisioned the certificate and key.
        value = tls_inputs[key].read_text() if key in tls_inputs else secrets.token_urlsafe(48)
        if not value.strip() or len(value.encode()) > 4096:
            raise SystemExit(f"{name} requires a nonempty Standard-tier value of at most 4096 bytes.")
        tags = {**common_tags, "Name": f"{owner}-{project}-param-{key.replace('_', '-')}"}
        payload = {
            "Name": name,
            "Value": value,
            "Type": "SecureString",
            "Tier": "Standard",
            "Overwrite": False,
            "Tags": [{"Key": tag, "Value": entry} for tag, entry in tags.items()],
        }
        result = subprocess.run(
            [*aws, "put-parameter", "--cli-input-json", "file:///dev/stdin"],
            input=json.dumps(payload), capture_output=True, text=True, timeout=60,
        )
        if result.returncode == 0:
            print(f"Created {name}")
        elif "(ParameterAlreadyExists)" in result.stderr:
            print(f"Reused {name}")
        else:
            raise SystemExit(f"Failed to create {name}. Check the operator role, owner tags, and Parameter Store access.")


if __name__ == "__main__":
    main()
