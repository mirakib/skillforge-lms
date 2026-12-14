#!/usr/bin/env bash
set -euo pipefail

tool=${1:?Specify trivy or gitleaks}
case "$tool" in
  trivy)
    owner=aquasecurity
    version=0.77.0
    archive="trivy_${version}_Linux-64bit.tar.gz"
    checksum=c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6
    ;;
  gitleaks)
    owner=gitleaks
    version=8.30.0
    archive="gitleaks_${version}_linux_x64.tar.gz"
    checksum=79a3ab579b53f71efd634f3aaf7e04a0fa0cf206b7ed434638d1547a2470a66e
    ;;
  *)
    printf 'Unknown scanner %s\n' "$tool" >&2
    exit 1
    ;;
esac

if [[ ! "$checksum" =~ ^[0-9a-f]{64}$ ]]; then
  printf 'Invalid pinned SHA-256 for %s %s. Expected 64 hexadecimal characters.\n' "$tool" "$version" >&2
  exit 1
fi

mkdir -p "$RUNNER_TEMP/bin"
archive_path="$RUNNER_TEMP/$archive"
curl --fail --silent --show-error --location --retry 3 --max-time 120 \
  "https://github.com/$owner/$tool/releases/download/v$version/$archive" -o "$archive_path"
printf '%s  %s\n' "$checksum" "$archive_path" | sha256sum --check
tar -xzf "$archive_path" -C "$RUNNER_TEMP/bin" "$tool"
