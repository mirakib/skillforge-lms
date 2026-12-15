#!/usr/bin/env bash
set -euo pipefail

work="$RUNNER_TEMP/learnhub-plan"
mkdir -p "$work"
scans=$(jq -cn --argjson dependency "$DEPENDENCY_SCAN" --argjson source "$SOURCE_SCAN" \
  --argjson secret "$SECRET_SCAN" --argjson image "$IMAGE_SCAN" \
  '{dependency:$dependency,source:$source,secret:$secret,image:$image}')
approved='[]'
decision_artifact=false

if [[ "${DEPLOYMENT:-publish-only}" != publish-only ]]; then
  [[ "$GITHUB_EVENT_NAME" == workflow_dispatch && "$GITHUB_REF" == refs/heads/main &&
      "$GITHUB_ACTOR" == "$REPO_OWNER" && "$TRIGGERING_ACTOR" == "$REPO_OWNER" && "$MODE" != abort ]] || {
    echo 'Deployments must be requested by the repository owner from main in build or proceed mode.' >&2
    exit 1
  }
fi

if [[ "$MODE" != build ]]; then
  [[ "$GITHUB_EVENT_NAME" == workflow_dispatch && "$GITHUB_REF" == refs/heads/main ]]
  [[ "$GITHUB_ACTOR" == "$REPO_OWNER" && "$TRIGGERING_ACTOR" == "$REPO_OWNER" ]]
  [[ "$REVIEW_RUN" =~ ^[0-9]+$ && -n "${REVIEW_REASON//[[:space:]]/}" ]]
  review_run=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$REVIEW_RUN")
  jq -e '(.path | split("@")[0]) == ".github/workflows/pipeline.yml" and
    .event == "workflow_dispatch" and .head_branch == "main" and .conclusion == "success" and
    .head_repository.full_name == .repository.full_name' <<< "$review_run" >/dev/null
  head_sha=$(jq -er '.head_sha | select(test("^[0-9a-f]{40}$"))' <<< "$review_run")
  gh run download "$REVIEW_RUN" --repo "$GITHUB_REPOSITORY" \
    --name "learnhub-review-$head_sha" --dir "$work"
  reviewed_sha=$(jq -er .source_commit "$work/review.json")
  [[ "$reviewed_sha" == "$head_sha" ]]
  if [[ "$MODE" == proceed ]]; then
    [[ "$reviewed_sha" == "$GITHUB_SHA" ]] || {
      echo "Main has moved. Run the selected scans on the current main commit first." >&2
      exit 1
    }
  fi
  approved=$(jq -ec '.findings | select(type == "array" and length > 0)' "$work/review.json")
  scans=$(jq -ec '.scans | select([.dependency,.source,.secret,.image] | all(type == "boolean"))' "$work/review.json")
  decisions=$(gh api --method GET "repos/$GITHUB_REPOSITORY/actions/artifacts" \
    -f name="learnhub-decision-$REVIEW_RUN" --paginate)
  if jq -se --arg run "$GITHUB_RUN_ID" 'any(.[].artifacts[];
      .expired == false and .workflow_run.head_branch == "main" and
      (.workflow_run.id | tostring) != $run)' <<< "$decisions" >/dev/null; then
    echo "A decision is already recorded for this review. Rerun the original decision run to retry it." >&2
    exit 1
  fi
  jq -n --arg decision "$MODE" --arg actor "$GITHUB_ACTOR" --arg reason "$REVIEW_REASON" \
    --arg run "$REVIEW_RUN" --arg source "$reviewed_sha" \
    '{decision:$decision,actor:$actor,reason:$reason,review_run:$run,source_commit:$source}' > "$work/decision.json"
  decision_artifact=true
elif [[ -n "$REVIEW_RUN" || -n "$REVIEW_REASON" ]]; then
  echo "Select proceed or abort to submit a review decision." >&2
  exit 1
fi

if [[ "$MODE" == abort ]]; then
  printf 'publish=false\nchecks=[]\ndecision_artifact=true\n' >> "$GITHUB_OUTPUT"
  printf 'Publishing aborted for review run %s.\n' "$REVIEW_RUN" >> "$GITHUB_STEP_SUMMARY"
  exit
fi

printf 'scans=%s\napproved=%s\ndecision_artifact=%s\n' \
  "$scans" "$approved" "$decision_artifact" >> "$GITHUB_OUTPUT"

if [[ "$GITHUB_REF" != refs/heads/main || "$GITHUB_EVENT_NAME" == pull_request ]]; then
  if [[ "$IMAGE_SCAN" == true ]]; then
    echo "Perform the opt-in image scan from main, where the registry is available." >&2
    exit 1
  fi
  checks=$(python3 infra/ci/release.py --baseline "$work/release.json" checks --before "$BEFORE")
  printf 'publish=false\nchecks=%s\n' "$checks" >> "$GITHUB_OUTPUT"
  exit
fi

if [[ "$MODE" == build ]]; then
  reviews=$(gh api --method GET "repos/$GITHUB_REPOSITORY/actions/artifacts" \
    -f name="learnhub-review-$GITHUB_SHA" --paginate)
  held_run=$(jq -rs '[.[].artifacts[] |
    select(.expired == false and .workflow_run.head_branch == "main" and
      .workflow_run.head_repository_id == .workflow_run.repository_id)] |
    max_by(.created_at).workflow_run.id // empty' <<< "$reviews")
  status=$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA/statuses" --paginate --jq '
    .[] | select(.context == "learnhub/ecr-security-review") | .state' | sed -n '1p')
  if [[ -n "$held_run" && "$status" != success ]]; then
    printf 'This commit already requires a publishing decision. Use Proceed or Abort with run %s.\n' "$held_run" >&2
    exit 1
  fi
  if [[ "$status" == pending && -z "$held_run" ]]; then
    echo "This commit is held and its review artifact is unavailable. Review a new commit before publishing." >&2
    exit 1
  fi
fi

: "${AWS_ACCESS_KEY_ID:?Set AWS_ECR_PUBLISH_ACCESS_KEY_ID}" \
  "${AWS_SECRET_ACCESS_KEY:?Set AWS_ECR_PUBLISH_SECRET_ACCESS_KEY}"
[[ "$AWS_ACCOUNT_ID" =~ ^[0-9]{12}$ && "$AWS_REGION" == ap-southeast-1 ]]
[[ $(aws sts get-caller-identity --query Account --output text) == "$AWS_ACCOUNT_ID" ]]

previous=$(gh api --method GET "repos/$GITHUB_REPOSITORY/actions/artifacts" \
  -f name=learnhub-published-release --paginate --jq '
    .artifacts[] | select(.expired == false and .workflow_run.head_branch == "main" and
      .workflow_run.repository_id == .workflow_run.head_repository_id) | .workflow_run.id' |
  awk -v current="$GITHUB_RUN_ID" '$0 != current' | sed -n '1p')
if [[ -n "$previous" ]]; then
  gh run download "$previous" --repo "$GITHUB_REPOSITORY" \
    --name learnhub-published-release --dir "$work"
fi

plan=$(python3 infra/ci/release.py --baseline "$work/release.json" detect)
services=$(jq -c .services <<< "$plan")
checks=$(jq -c '[.services[] | select(. != "postgres" and . != "mongodb" and . != "rabbitmq")]' <<< "$plan")
revision=$(jq -r .previous_revision <<< "$plan")
if [[ $(jq -r .rotate_bootstrap <<< "$plan") == true ]]; then
  revision=$((GITHUB_RUN_ID * 1000 + GITHUB_RUN_ATTEMPT))
fi
printf 'publish=true\nchecks=%s\nservices=%s\nbaseline=%s\nbaseline_run=%s\nrevision=%s\n' \
  "$checks" "$services" "$(jq -c .baseline <<< "$plan")" "$previous" "$revision" >> "$GITHUB_OUTPUT"
printf 'Images selected for publishing: %s\n' "$services"
