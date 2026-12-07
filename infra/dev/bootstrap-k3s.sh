#!/usr/bin/env bash
# W2-S1-T2 / Redmine #660773. Run inside the dedicated local DEV VM.
set -euo pipefail

readonly k3s_version='v1.37.3+k3s1'
readonly node_name='learnhub-dev'
readonly kubeconfig='/etc/rancher/k3s/k3s.yaml'
readonly installer_url="https://raw.githubusercontent.com/k3s-io/k3s/${k3s_version}/install.sh"

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

(( EUID == 0 )) || fail 'Run inside the DEV VM with sudo bash infra/dev/bootstrap-k3s.sh.'
[[ $(ps -p 1 -o comm=) == systemd ]] || fail 'The DEV VM must use systemd.'

if command -v k3s >/dev/null 2>&1; then
    installed_version=$(k3s --version | awk 'NR == 1 { print $3 }')
    [[ $installed_version == "$k3s_version" ]] ||
        fail "Found K3s ${installed_version}; this bootstrap expects ${k3s_version}."
fi

if ! command -v k3s >/dev/null 2>&1 || ! systemctl cat k3s.service >/dev/null 2>&1; then
    command -v curl >/dev/null 2>&1 || fail 'Install curl in the DEV VM image.'
    installer=$(mktemp)
    trap 'rm -f -- "$installer"' EXIT

    printf 'Installing K3s %s on %s\n' "$k3s_version" "$node_name"
    curl --proto '=https' --fail --silent --show-error --location \
        --connect-timeout 10 --max-time 60 --retry 3 --retry-max-time 120 \
        --output "$installer" "$installer_url"

    # K3s installer options: https://docs.k3s.io/reference/env-variables
    INSTALL_K3S_VERSION="$k3s_version" INSTALL_K3S_SKIP_ENABLE=true \
        sh "$installer" server \
        --node-name "$node_name" \
        --write-kubeconfig-mode 0600 \
        --secrets-encryption \
        --disable=traefik \
        --disable=servicelb
fi

systemctl enable k3s.service
systemctl start --no-block k3s.service

kubectl=(k3s kubectl --kubeconfig "$kubeconfig" --request-timeout=5s)
ready_deadline=$((SECONDS + 180))
printf 'Waiting for node %s to become Ready\n' "$node_name"
until [[ $("${kubectl[@]}" get node "$node_name" \
    -o 'jsonpath={.status.conditions[?(@.type=="Ready")].status}' 2>/dev/null) == True ]]; do
    (( SECONDS < ready_deadline )) ||
        fail 'The DEV node did not become Ready. Inspect sudo journalctl -u k3s -n 100 --no-pager inside the VM.'
    sleep 2
done

nodes=$("${kubectl[@]}" get nodes -o name)
[[ $nodes == "node/$node_name" ]] || fail "Expected exactly one node named ${node_name}."

k3s --version
"${kubectl[@]}" get nodes -o wide
