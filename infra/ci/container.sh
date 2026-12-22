#!/usr/bin/env bash
set -euo pipefail

work="$RUNNER_TEMP/learnhub-containers"
mkdir -p "$work/digests" "$work/sbom" "$work/reports"
registry="$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"
prefix=trainee-30255-learnhub-ecr
mapfile -t services < <(jq -r '.[]' <<< "$SERVICES")

login_ecr() {
  [[ $(aws sts get-caller-identity --query Account --output text) == "$AWS_ACCOUNT_ID" ]]
  aws ecr get-login-password | docker login --username AWS --password-stdin "$registry"
  trap 'docker logout "$registry" >/dev/null' EXIT
}

case "$1" in
  prepare)
    if (( ${#services[@]} == 0 )); then
      exit 0
    fi
    login_ecr
    for service in "${services[@]}"; do
      repository="$prefix-$service"
      result=$(aws ecr batch-get-image --repository-name "$repository" \
        --image-ids "imageTag=sha-$GITHUB_SHA" --output json)
      if jq -e '([.failures[].failureCode] == ["ImageNotFound"]) and (.images | length == 0)' \
        <<< "$result" >/dev/null; then
        continue
      fi
      digest=$(jq -er 'select(.failures | length == 0) | .images[0].imageId.imageDigest' <<< "$result")
      docker pull --platform linux/amd64 "$registry/$repository@$digest"
      docker tag "$registry/$repository@$digest" "learnhub-candidate:$service"
      touch "$work/reused-$service"
    done
    ;;
  build)
    if (( ${#services[@]} == 0 )); then
      exit 0
    fi
    : "${DHI_USERNAME:?Set DHI_USERNAME}" "${DHI_TOKEN:?Set DHI_TOKEN}"
    printf '%s' "$DHI_TOKEN" | docker login dhi.io --username "$DHI_USERNAME" --password-stdin
    trap 'docker logout dhi.io >/dev/null' EXIT
    bash infra/ci/scanners.sh trivy
    for service in "${services[@]}"; do
      image="learnhub-candidate:$service"
      action='Built'
      if [[ ! -f "$work/reused-$service" ]]; then
        case "$service" in
          frontend|users|courses|enrollments|notifications)
            docker build --pull --platform linux/amd64 --file "services/$service/Dockerfile" --tag "$image" .
            ;;
          postgres)
            docker build --pull --platform linux/amd64 --file infra/postgres/Dockerfile --tag "$image" infra/postgres
            ;;
          mongodb|rabbitmq)
            for key in JWT_SECRET POSTGRES_ADMIN_PASSWORD USERS_DB_PASSWORD COURSES_DB_PASSWORD \
              ENROLLMENTS_DB_PASSWORD MONGO_ADMIN_PASSWORD NOTIFICATIONS_DB_PASSWORD AMQP_PASSWORD; do
              printf '%s=compose-build-only\n' "$key"
            done > "$RUNNER_TEMP/compose-build.env"
            source=$(docker compose --env-file "$RUNNER_TEMP/compose-build.env" config --format json |
              jq -er --arg service "$service" '.services[$service].image')
            docker pull --platform linux/amd64 "$source"
            docker tag "$source" "$image"
            action='Pulled upstream image'
            ;;
          *) exit 1 ;;
        esac
      else
        action='Reused commit-tagged image'
      fi
      jq -n --arg action "$action" --arg id "$(docker image inspect --format '{{.Id}}' "$image")" \
        '{action:$action,image_id:$id}' > "$work/reports/image-$service.json"
      case "$service" in
        users|courses|enrollments)
          python3 -m compileall -q "services/$service" services/common
          ;;
        notifications)
          docker run --rm --network none \
            --mount "type=bind,src=$PWD/services/notifications/events.test.js,dst=/app/events.test.js,readonly" \
            "$image" --test /app/events.test.js
          ;;
        frontend) docker run --rm --network none --entrypoint nginx "$image" -t ;;
        postgres) docker run --rm --network none --entrypoint postgres "$image" --version ;;
        mongodb) docker run --rm --network none --entrypoint mongod "$image" --version ;;
        rabbitmq) docker run --rm --network none --entrypoint rabbitmqctl "$image" --version ;;
      esac
      "$RUNNER_TEMP/bin/trivy" image --image-src docker \
        --format cyclonedx --output "$work/sbom/$service.cdx.json" "$image"
    done
    ;;
  scan)
    if [[ ! -x "$RUNNER_TEMP/bin/trivy" ]]; then
      bash infra/ci/scanners.sh trivy
    fi
    scan_services=("${services[@]}")
    if [[ "$PUBLISH" == true ]]; then
      scan_services=(frontend users courses enrollments notifications postgres mongodb rabbitmq)
      login_ecr
    fi
    for service in "${scan_services[@]}"; do
      if jq -e --arg service "$service" 'index($service) != null' <<< "$SERVICES" >/dev/null; then
        image="learnhub-candidate:$service"
      else
        image=$(jq -er --arg service "$service" '.images[$service]' <<< "$BASELINE")
        docker pull --platform linux/amd64 "$image"
      fi
      "$RUNNER_TEMP/bin/trivy" image --image-src docker --scanners vuln \
        --format json --output "$work/scan-$service.json" "$image"
      jq '[.Results[]? | .Vulnerabilities[]? | {id:.VulnerabilityID, severity:.Severity,
        package:.PkgName, installed:.InstalledVersion, fixed:.FixedVersion}] | unique' \
        "$work/scan-$service.json" > "$work/reports/scan-$service.json"
      jq --arg service "$service" '[.Results[]? | .Vulnerabilities[]? | select(.Severity == "CRITICAL") |
        ["image", $service, .VulnerabilityID, .PkgName, .InstalledVersion]]' "$work/scan-$service.json" \
        > "$work/findings-$service.json"
    done
    ;;
  push)
    if (( ${#services[@]} == 0 )); then
      printf '{}\n' > "$work/no-new-images.json"
      exit 0
    fi
    login_ecr
    for service in "${services[@]}"; do
      repository="$prefix-$service"
      tag="sha-$GITHUB_SHA"
      image="learnhub-candidate:$service"
      remote=$(aws ecr batch-get-image --repository-name "$repository" --image-ids "imageTag=$tag" --output json)
      if jq -e '([.failures[].failureCode] == ["ImageNotFound"]) and (.images | length == 0)' \
        <<< "$remote" >/dev/null; then
        docker tag "$image" "$registry/$repository:$tag"
        docker push --platform linux/amd64 "$registry/$repository:$tag"
        remote=$(aws ecr batch-get-image --repository-name "$repository" --image-ids "imageTag=$tag" --output json)
      fi
      digest=$(jq -er 'select(.failures | length == 0) | .images[0].imageId.imageDigest' <<< "$remote")
      remote_config=$(jq -er '.images[0].imageManifest | fromjson | .config.digest' <<< "$remote")
      [[ "$remote_config" == "$(docker image inspect --format '{{.Id}}' "$image")" ]] || {
        printf 'ECR already has a different image for immutable tag %s. Verify the existing image or publish a new commit.\n' "$tag" >&2
        exit 1
      }
      jq -n --arg service "$service" --arg image "$registry/$repository@$digest" \
        '{service:$service,image:$image}' > "$work/digests/image-$service.json"
    done
    ;;
  *) exit 1 ;;
esac
