#!/usr/bin/env bash
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
config=/etc/learnhub/bootstrap.json

retry() {
    local attempt
    for attempt in 1 2 3; do
        if "$@"; then
            return 0
        fi
        if ((attempt < 3)); then
            sleep "$((attempt * 5))"
        fi
    done
    return 1
}

download() {
    curl --fail --silent --show-error --location --proto '=https' \
        --proto-redir '=https' --connect-timeout 10 --max-time 180 \
        --retry 4 --retry-max-time 120 --output "$2" "$1"
}

retry apt-get -o Acquire::Retries=3 update
retry apt-get -o DPkg::Lock::Timeout=120 -y --no-install-recommends install \
    ca-certificates curl python3 snapd unzip

get_config() {
    python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$config" "$1"
}

node_name=$(get_config node_name)
k3s_version=$(get_config k3s_version)
helm_version=$(get_config helm_version)
provider_url=$(get_config ecr_credential_provider_url)
provider_sha256=$(get_config ecr_credential_provider_sha256)

# Canonical's Ubuntu AWS images use the AWS-managed SSM Agent snap.
if systemctl cat amazon-ssm-agent.service >/dev/null 2>&1; then
    systemctl enable --now amazon-ssm-agent.service
    agent_version=$(amazon-ssm-agent -version | awk 'NR == 1 {print $NF}')
else
    timeout 180 snap wait system seed.loaded
    if snap list amazon-ssm-agent >/dev/null 2>&1; then
        retry timeout 180 snap refresh amazon-ssm-agent --channel=latest/stable
    else
        retry timeout 180 snap install amazon-ssm-agent --classic --channel=latest/stable
    fi
    snap start --enable amazon-ssm-agent
    agent_version=$(snap run amazon-ssm-agent -version | awk 'NR == 1 {print $NF}')
fi

if ! dpkg --compare-versions "$agent_version" ge 3.3.2746.0; then
    printf 'SSM Agent %s requires an update for secure Run Command parameter interpolation.\n' "$agent_version" >&2
    exit 1
fi

work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

# Ubuntu Noble does not ship an awscli package. Install the pinned AWS CLI v2 build.
aws_cli_version=2.43.5
aws_cli_sha256=79708dd15abac523dbc878ee4354169651b35c3b7590794402ce9bfe01117606
download "https://awscli.amazonaws.com/awscli-exe-linux-x86_64-${aws_cli_version}.zip" "$work/awscli.zip"
printf '%s  %s\n' "$aws_cli_sha256" "$work/awscli.zip" | sha256sum --check --status
unzip -q "$work/awscli.zip" -d "$work"
"$work/aws/install" --update

helm_archive="helm-${helm_version}-linux-amd64.tar.gz"
download "https://get.helm.sh/$helm_archive" "$work/helm.tar.gz"
download "https://get.helm.sh/$helm_archive.sha256" "$work/helm.sha256"
helm_sha256=$(awk 'NR == 1 {print $1}' "$work/helm.sha256")
printf '%s  %s\n' "$helm_sha256" "$work/helm.tar.gz" | sha256sum --check --status
tar -xzf "$work/helm.tar.gz" -C "$work" linux-amd64/helm
install -m 0755 "$work/linux-amd64/helm" /usr/local/bin/helm

download "$provider_url" "$work/ecr-credential-provider"
printf '%s  %s\n' "$provider_sha256" "$work/ecr-credential-provider" | sha256sum --check --status
install -d -m 0755 /var/lib/rancher/credentialprovider/bin /etc/rancher/k3s
install -m 0755 "$work/ecr-credential-provider" /var/lib/rancher/credentialprovider/bin/ecr-credential-provider

python3 - "$config" <<'PY'
import json
from pathlib import Path
import sys

settings = json.loads(Path(sys.argv[1]).read_text())
credential_config = "/etc/rancher/k3s/ecr-credential-provider.json"
Path(credential_config).write_text(json.dumps({
    "apiVersion": "kubelet.config.k8s.io/v1",
    "kind": "CredentialProviderConfig",
    "providers": [{
        "name": "ecr-credential-provider",
        "matchImages": [settings["registry_host"]],
        "defaultCacheDuration": "6h",
        "apiVersion": "credentialprovider.kubelet.k8s.io/v1",
    }],
}))
Path("/etc/rancher/k3s/config.yaml").write_text(json.dumps({
    "node-name": settings["node_name"],
    "write-kubeconfig-mode": "0600",
    "secrets-encryption": True,
    "image-credential-provider-bin-dir": "/var/lib/rancher/credentialprovider/bin",
    "image-credential-provider-config": credential_config,
    "kubelet-arg": ["container-log-max-size=10Mi", "container-log-max-files=3"],
}))
PY

download "https://raw.githubusercontent.com/k3s-io/k3s/$k3s_version/install.sh" "$work/install-k3s.sh"
INSTALL_K3S_VERSION="$k3s_version" INSTALL_K3S_SKIP_START=true sh "$work/install-k3s.sh" server
systemctl enable --now k3s.service

k3s kubectl wait "node/$node_name" --for=create --timeout=180s
k3s kubectl wait "node/$node_name" --for=condition=Ready --timeout=180s
k3s kubectl -n kube-system wait --for=create deployment/traefik --timeout=180s
k3s kubectl -n kube-system wait --for=create service/traefik --timeout=180s
k3s kubectl -n kube-system rollout status deployment/traefik --timeout=180s
k3s kubectl apply -f /etc/learnhub/storage-class.yaml
k3s kubectl create namespace learnhub-prod --dry-run=client -o yaml | k3s kubectl apply -f -
printf 'LearnHub PROD platform bootstrap complete.\n'
