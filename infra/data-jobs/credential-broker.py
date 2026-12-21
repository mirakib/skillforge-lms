#!/usr/bin/env python3
"""Return scoped STS credentials to authenticated PROD data-job service accounts."""

import json
import os
from pathlib import Path
import re
import socketserver
import subprocess
import sys


AUDIENCE = "learnhub-data-jobs"
SOCKET = Path("/run/learnhub-data-jobs/credentials.sock")
SERVICE_ACCOUNTS = {
    f"system:serviceaccount:learnhub-prod:learnhub-{name}": name
    for name in ("enrollment-export", "database-backup")
}


def command(args, body=None):
    result = subprocess.run(
        args, input=body, text=True, capture_output=True, check=True, timeout=15
    )
    return json.loads(result.stdout)


def authenticate(token):
    review = {
        "apiVersion": "authentication.k8s.io/v1",
        "kind": "TokenReview",
        "spec": {"token": token, "audiences": [AUDIENCE]},
    }
    result = command(
        ["k3s", "kubectl", "--kubeconfig=/etc/rancher/k3s/k3s.yaml",
         "--request-timeout=10s", "create", "-f", "-", "-o", "json"],
        json.dumps(review),
    )["status"]
    username = result.get("user", {}).get("username")
    if not result.get("authenticated") or AUDIENCE not in result.get("audiences", []):
        raise ValueError("The projected Kubernetes token was not accepted.")
    if username not in SERVICE_ACCOUNTS:
        raise ValueError("This service account cannot request data job credentials.")
    return SERVICE_ACCOUNTS[username]


class Request(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(20)
        try:
            raw = self.rfile.readline(16_385)
            if not raw.endswith(b"\n") or len(raw) > 16_384:
                raise ValueError("Malformed credential request.")
            token = raw.strip().decode("ascii")
            if not re.fullmatch(r"[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", token):
                raise ValueError("Malformed projected token.")
            job = authenticate(token)
            credentials = command([
                "aws", "sts", "assume-role", "--region", os.environ["AWS_REGION"],
                "--role-arn", f'{os.environ["ROLE_ARN_PREFIX"]}{job}',
                "--role-session-name", f"learnhub-{job}", "--duration-seconds", "3600",
                "--no-cli-pager", "--output", "json",
            ])["Credentials"]
            self.wfile.write(json.dumps(credentials).encode("utf-8") + b"\n")
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            print("Data job credential request failed.", file=sys.stderr, flush=True)
            try:
                self.wfile.write(b'{"error":"Credential request failed"}\n')
            except OSError:
                pass


def main():
    if not re.fullmatch(r"arn:aws:iam::[0-9]{12}:role/trainee-[0-9]+-learnhub-role-",
                        os.environ["ROLE_ARN_PREFIX"]):
        raise ValueError("Set the exact LearnHub role ARN prefix.")
    if SOCKET.is_socket():
        SOCKET.unlink()
    with socketserver.UnixStreamServer(str(SOCKET), Request) as server:
        os.chown(SOCKET, 0, 65532)
        SOCKET.chmod(0o660)
        server.serve_forever()


if __name__ == "__main__":
    main()
