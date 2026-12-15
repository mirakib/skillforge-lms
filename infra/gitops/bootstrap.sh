#!/usr/bin/env bash
set -euo pipefail

target=${1:-}
key=${2:-}
case "$target" in
  dev) namespace=learnhub-dev; values=dev; verifier=learnhub-deploy ;;
  production) namespace=learnhub-prod; values=prod; verifier=learnhub-verify ;;
  *) printf 'Usage: %s {dev|production} SSH_DEPLOY_KEY_FILE\n' "$0" >&2; exit 2 ;;
esac
[[ -r "$key" ]] || { echo 'Provide the environment read-only GitHub deploy key file.' >&2; exit 2; }

directory=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if command -v k3s >/dev/null; then
  kubectl=(k3s kubectl)
else
  kubectl=(kubectl)
fi

"${kubectl[@]}" create namespace argocd --dry-run=client -o yaml | "${kubectl[@]}" apply -f -
"${kubectl[@]}" create namespace "$namespace" --dry-run=client -o yaml | "${kubectl[@]}" apply -f -
"${kubectl[@]}" apply --server-side -k "$directory/core"
"${kubectl[@]}" wait --for=condition=Established crd/applicationsets.argoproj.io --timeout=90s

"${kubectl[@]}" -n argocd create secret generic learnhub-git --dry-run=client -o json \
  --from-literal=type=git --from-literal=url=ssh://git@ssh.github.com:443/mirakib/skillforge-lms.git \
  --from-file="sshPrivateKey=$key" |
  python3 -c 'import json,sys; secret=json.load(sys.stdin); secret["metadata"]["labels"]={"argocd.argoproj.io/secret-type":"repository"}; json.dump(secret,sys.stdout)' |
  "${kubectl[@]}" apply --server-side -f -

sed -e "s/__TARGET__/$target/g" -e "s/__NAMESPACE__/$namespace/g" -e "s/__VALUES__/$values/g" \
  "$directory/applicationset.yaml" | "${kubectl[@]}" apply --server-side -f -
sed -e "s/__NAMESPACE__/$namespace/g" -e "s/__VERIFIER__/$verifier/g" \
  "$directory/verifier-access.yaml" | "${kubectl[@]}" apply --server-side -f -

for workload in statefulset/argocd-application-controller deployment/argocd-repo-server \
  deployment/argocd-applicationset-controller deployment/argocd-redis; do
  "${kubectl[@]}" -n argocd rollout status "$workload" --timeout=300s
done
