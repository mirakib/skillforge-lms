#!/usr/bin/env bash
set -euo pipefail

namespace=learnhub-dev
kubeconfig="${KUBECONFIG:-$HOME/.kube/learnhub-dev}"
kubectl=(k3s kubectl --kubeconfig "$kubeconfig" --namespace "$namespace")
release_json=${2:-}

refresh_pull_secret() {
    local registry=$1
    [[ $registry =~ ^[0-9]{12}\.dkr\.ecr\.ap-southeast-1\.amazonaws\.com$ ]]
    : "${LEARNHUB_ECR_AUTH_USER:?Set the DEV ECR credential owner}"
    sudo -n -H -u "$LEARNHUB_ECR_AUTH_USER" /usr/local/sbin/learnhub-dev-ecr-password |
      python3 -c '
import base64
import json
import sys

password = sys.stdin.read().strip()
if not password:
    raise SystemExit("No ECR pull credential was issued.")
auth = base64.b64encode(("AWS:" + password).encode()).decode()
print(json.dumps({"auths": {sys.argv[1]: {"auth": auth}}}))
' "$registry" |
      "${kubectl[@]}" --request-timeout=15s create secret generic learnhub-ecr-pull \
        --type=kubernetes.io/dockerconfigjson --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o json |
      "${kubectl[@]}" --request-timeout=15s apply --server-side --field-manager=learnhub-dev-release -f -
}

case "${1:-}" in
  preflight)
    : "${LEARNHUB_URL:?Set the DEV ingress URL}"
    : "${AWS_ACCOUNT_ID:?Set AWS_ACCOUNT_ID}"
    : "${AWS_REGION:?Set AWS_REGION}"
    [[ $AWS_ACCOUNT_ID =~ ^[0-9]{12}$ && $AWS_REGION == ap-southeast-1 ]]
    "${kubectl[@]}" --request-timeout=10s get --raw /readyz >/dev/null
    "${kubectl[@]}" --request-timeout=10s auth can-i patch deployments --quiet
    # An HTTP response proves the ingress is reachable on a first install.
    http_status=$(curl --noproxy '*' --silent --show-error --connect-timeout 5 --max-time 10 \
      --output /dev/null --write-out '%{http_code}' "${LEARNHUB_URL%/}/health/live")
    registry_status=$(curl --silent --show-error --connect-timeout 5 --max-time 10 \
      --retry 4 --retry-all-errors --retry-max-time 35 --output /dev/null --write-out '%{http_code}' \
      "https://$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/v2/")
    # ECR responds with 401 before registry authentication.
    [[ $registry_status == 401 || $registry_status == 200 ]] ||
      { echo "Unexpected DEV ECR response (HTTP $registry_status)." >&2; exit 1; }
    printf 'DEV API and ECR reachable. Ingress responded with HTTP %s.\n' "$http_status"
    ;;
  refresh-pull)
    refresh_pull_secret "$2"
    ;;
  deploy)
    registry=$(jq -er '.images.frontend | split("/")[0]' "$release_json")
    refresh_pull_secret "$registry"
    jq '{images, bootstrap: {revision: .bootstrap_revision}, imagePullPolicy: "IfNotPresent",
         imagePullSecrets: {application: [{name: "learnhub-ecr-pull"}],
                            infrastructure: [{name: "learnhub-ecr-pull"}]}}' "$release_json" |
      helm upgrade --install learnhub infra/helm/learnhub --kubeconfig "$kubeconfig" --namespace "$namespace" \
        --reset-then-reuse-values -f infra/helm/learnhub/values-dev.yaml -f - \
        --wait --wait-for-jobs --rollback-on-failure --timeout 10m
    ;;
  verify)
    : "${LEARNHUB_URL:?Set the DEV ingress URL}"
    : "${DEMO_PASSWORD:?Set the seeded DEV demo password}"
    export LEARNHUB_URL="${LEARNHUB_URL%/}"
    "${kubectl[@]}" --request-timeout=15s get deployment,statefulset \
      -l app.kubernetes.io/name=learnhub -o json |
      jq -e --slurpfile release "$release_json" '
        [.items[] | {key: .metadata.name, value: .spec.template.spec.containers[0].image}] |
        from_entries == $release[0].images' >/dev/null
    curl --noproxy '*' --fail --silent --show-error --connect-timeout 5 --max-time 10 \
      --output /dev/null "$LEARNHUB_URL/health/live"
    python3 tests/smoke.py
    ;;
  *)
    printf 'Usage: %s {preflight|refresh-pull REGISTRY|deploy RELEASE_JSON|verify RELEASE_JSON}\n' "$0" >&2
    exit 2
    ;;
esac
