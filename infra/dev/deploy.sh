#!/usr/bin/env bash
set -euo pipefail

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
readonly repo_root
readonly chart="$repo_root/infra/helm/learnhub"
readonly namespace=learnhub-dev
readonly release=learnhub
readonly kubeconfig=/etc/rancher/k3s/k3s.yaml
kubectl=(sudo k3s kubectl --kubeconfig "$kubeconfig")
helm_cluster=(sudo helm --kubeconfig "$kubeconfig" --namespace "$namespace")
overrides=()
refresh_images=false

while (($#)); do
    case "$1" in
        --values)
            [[ $# -ge 2 && -f $2 ]] || fail 'Pass an existing Helm values file after --values.'
            overrides+=(-f "$2")
            shift 2
            ;;
        --refresh-images)
            refresh_images=true
            shift
            ;;
        --help|-h)
            printf 'Usage: bash infra/dev/deploy.sh [--values FILE] [--refresh-images]\n'
            exit 0
            ;;
        *) fail "Unknown option: $1. Run with --help for usage." ;;
    esac
done

for tool in sudo k3s helm curl; do
    command -v "$tool" >/dev/null || fail "Install $tool in the DEV VM before deploying."
done

node=$("${kubectl[@]}" get nodes -o name)
[[ $node == node/learnhub-dev ]] || fail 'Expected the dedicated learnhub-dev K3s node.'
"${kubectl[@]}" -n kube-system wait --for=create deployment/traefik service/traefik --timeout=120s ||
    fail 'Traefik is unavailable. Enable the bundled Traefik and ServiceLB components in DEV.'
"${kubectl[@]}" -n kube-system rollout status deployment/traefik --timeout=120s ||
    fail 'Traefik did not become ready. Check its pods in kube-system.'
"${kubectl[@]}" -n kube-system wait service/traefik \
    --for='jsonpath={.status.loadBalancer.ingress[*].ip}' --timeout=120s ||
    fail 'Traefik has no ServiceLB IP. Check that ServiceLB is enabled and ports 80 and 443 are available.'

existing_namespace=$("${kubectl[@]}" get namespace "$namespace" --ignore-not-found -o name)
existing_release=
previous_values='{}'
if [[ -n $existing_namespace ]]; then
    existing_release=$("${helm_cluster[@]}" list --filter "^${release}$" --short)
    if [[ -n $existing_release ]]; then
        previous_values=$("${helm_cluster[@]}" get values "$release" -o yaml)
    fi
fi

# A Helm uninstall removes the values of an adopted release. Its original
# bootstrap resources can remain alongside the retained PostgreSQL claim.
if [[ -n $existing_namespace && -z $existing_release ]]; then
    legacy_bootstrap=$("${kubectl[@]}" -n "$namespace" get configmap/learnhub-postgres-bootstrap \
        --ignore-not-found -o 'jsonpath={.metadata.name}{":"}{.metadata.annotations.meta\.helm\.sh/release-name}')
    if [[ $legacy_bootstrap == learnhub-postgres-bootstrap: ]]; then
        postgres_phase=$("${kubectl[@]}" -n "$namespace" get pvc/data-postgres-0 \
            --ignore-not-found -o 'jsonpath={.status.phase}')
        bootstrap_complete=$("${kubectl[@]}" -n "$namespace" get job/postgres-bootstrap-v1 \
            --ignore-not-found -o 'jsonpath={.status.conditions[?(@.type=="Complete")].status}')
        if [[ $postgres_phase == Bound && $bootstrap_complete == True ]]; then
            previous_values=$'bootstrap:\n  enabled: false'
            printf 'Reusing the initialized DEV PostgreSQL volume from the legacy deployment.\n'
        fi
    fi
fi

values=(-f "$chart/values-dev.yaml" -f - "${overrides[@]}" --set ingress.enabled=true)
rendered=$(helm template "$release" "$chart" --namespace "$namespace" "${values[@]}" <<< "$previous_values")
mapfile -t images < <(awk '$1 == "image:" {gsub(/"/, "", $2); print $2}' <<< "$rendered" | sort -u)
((${#images[@]})) || fail 'No container images found in the rendered DEV chart.'
cached_images=$(sudo k3s ctr images list -q)
imports=()
for image in "${images[@]}"; do
    if "$refresh_images" || ! grep -Fxq -- "$image" <<< "$cached_images"; then
        imports+=("$image")
    fi
done
if ((${#imports[@]})); then
    command -v docker >/dev/null || fail 'Docker is required to import the missing or refreshed DEV images.'
    docker image inspect "${imports[@]}" >/dev/null ||
        fail 'Build or pull the requested DEV images into Docker first. See docs/deployment.md.'
    printf 'Importing %s DEV images into K3s\n' "${#imports[@]}"
    docker save "${imports[@]}" | sudo k3s ctr images import --platform linux/amd64 -
fi

if [[ -z $existing_namespace ]]; then
    "${kubectl[@]}" create namespace "$namespace"
fi

provision_secrets() (
    set +x
    local existing mapping name key variable value
    local -a missing=()
    local -a secret_mapping=(
        'learnhub-auth jwt-secret JWT_SECRET'
        'learnhub-postgres-admin password POSTGRES_ADMIN_PASSWORD'
        'learnhub-users-db password USERS_DB_PASSWORD'
        'learnhub-courses-db password COURSES_DB_PASSWORD'
        'learnhub-enrollments-db password ENROLLMENTS_DB_PASSWORD'
        'learnhub-mongo-admin password MONGO_ADMIN_PASSWORD'
        'learnhub-notifications-db password NOTIFICATIONS_DB_PASSWORD'
        'learnhub-broker password AMQP_PASSWORD'
        'learnhub-demo password DEMO_PASSWORD'
    )
    existing=$("${kubectl[@]}" -n "$namespace" get secrets -o name)
    for mapping in "${secret_mapping[@]}"; do
        read -r name key variable <<< "$mapping"
        if ! grep -Fxq -- "secret/$name" <<< "$existing"; then
            missing+=("$mapping")
        fi
    done
    ((${#missing[@]})) || return 0
    if [[ -f $repo_root/.env ]]; then
        source "$repo_root/.env"
    fi
    for mapping in "${missing[@]}"; do
        read -r name key variable <<< "$mapping"
        [[ $variable == DEMO_PASSWORD || -n ${!variable-} ]] ||
            fail "Set $variable in .env to create the missing DEV Secret $name."
    done
    for mapping in "${missing[@]}"; do
        read -r name key variable <<< "$mapping"
        value=${!variable-}
        if [[ -n $value ]]; then
            printf '%s' "$value" | "${kubectl[@]}" -n "$namespace" create secret generic "$name" \
                --from-file="$key=/dev/stdin"
        fi
    done
)
provision_secrets

"${helm_cluster[@]}" upgrade --install "$release" "$chart" --reset-values \
    "${values[@]}" --wait --wait-for-jobs --timeout 10m <<< "$previous_values"

if "$refresh_images" && [[ -n $existing_release ]]; then
    "${kubectl[@]}" -n "$namespace" rollout restart deployment -l app.kubernetes.io/name=learnhub
    "${kubectl[@]}" -n "$namespace" rollout status deployment -l app.kubernetes.io/name=learnhub --timeout=10m
fi

address=$("${kubectl[@]}" -n kube-system get service traefik -o 'jsonpath={.status.loadBalancer.ingress[0].ip}')
host=$("${kubectl[@]}" -n "$namespace" get ingress learnhub -o 'jsonpath={.spec.rules[0].host}')
tls_secret=$("${kubectl[@]}" -n "$namespace" get ingress learnhub -o 'jsonpath={.spec.tls[0].secretName}')
if [[ $address == *:* ]]; then
    address="[$address]"
fi
scheme=http
port=80
if [[ -n $tls_secret ]]; then
    scheme=https
    port=443
fi
url="$scheme://${host:-$address}"
resolve=()
if [[ -n $host ]]; then
    resolve=(--resolve "$host:$port:$address")
fi
for path in / /health/live /api/courses/catalog; do
    curl --noproxy '*' --fail --silent --show-error --output /dev/null \
        --connect-timeout 3 --max-time 8 --retry 8 --retry-all-errors --retry-max-time 45 \
        "${resolve[@]}" "$url$path" || fail "Ingress check failed for $url$path via $address."
done
printf '\nLearnHub DEV is ready at %s\n' "$url"
if [[ -n $host ]]; then
    printf 'Point %s to %s in DNS or your hosts file.\n' "$host" "$address"
fi
