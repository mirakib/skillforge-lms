#!/usr/bin/env bash
set -euo pipefail

: "${AWS_ACCOUNT_ID:?Set AWS_ACCOUNT_ID}"
: "${PROD_INSTANCE_ID:?Set PROD_INSTANCE_ID to the LearnHub EC2 instance}"
: "${AWS_REGION:?Set AWS_REGION}"
[[ $AWS_REGION == ap-southeast-1 && $PROD_INSTANCE_ID =~ ^i-[0-9a-f]{17}$ ]] || exit 2
document=trainee-30255-learnhub-ssm-deploy
aws=(aws --region "$AWS_REGION" --no-cli-pager --cli-connect-timeout 5 --cli-read-timeout 30)

case "${1:-}" in
  preflight)
    account=$("${aws[@]}" sts get-caller-identity --query Account --output text)
    [[ $account == "$AWS_ACCOUNT_ID" ]] || { echo 'Unexpected AWS account.' >&2; exit 1; }
    ping=$("${aws[@]}" ssm describe-instance-information \
      --filters "Key=InstanceIds,Values=$PROD_INSTANCE_ID" \
      --query 'InstanceInformationList[0].PingStatus' --output text)
    [[ $ping == Online ]] || { echo "PROD SSM agent is not online ($ping)." >&2; exit 1; }
    version=$("${aws[@]}" ssm describe-document --name "$document" \
      --query 'Document.DefaultVersion' --output text)
    [[ $version =~ ^[1-9][0-9]*$ ]] || { echo 'PROD deployment document is unavailable.' >&2; exit 1; }
    printf 'document_version=%s\n' "$version" >> "${GITHUB_OUTPUT:?}"
    printf 'PROD node %s is reachable through SSM and deployment document v%s is available.\n' \
      "$PROD_INSTANCE_ID" "$version"
    ;;
  deploy)
    : "${PROD_RELEASE_BUCKET:?Set PROD_RELEASE_BUCKET}"
    : "${PROD_DOCUMENT_VERSION:?Run PROD reachability first}"
    directory=${2:?Provide the release artifact directory}
    commit=$(jq -er '.source_commit | select(test("^[a-f0-9]{40}$"))' "$directory/release.json")
    key="releases/$commit/learnhub.tar.gz"
    version=$("${aws[@]}" s3api put-object --bucket "$PROD_RELEASE_BUCKET" --key "$key" \
      --body "$directory/learnhub.tar.gz" --query VersionId --output text)
    [[ -n $version && $version != None && $version != null ]] ||
      { echo 'The release bucket did not return an object version.' >&2; exit 1; }
    checksum=$(sha256sum "$directory/learnhub.tar.gz" | cut -d ' ' -f 1)
    parameters=$(jq -cn --arg key "$key" --arg version "$version" --arg checksum "$checksum" \
      '{ReleaseKey:[$key], VersionId:[$version], BundleSha256:[$checksum]}')
    command_id=$("${aws[@]}" ssm send-command --document-name "$document" \
      --document-version "$PROD_DOCUMENT_VERSION" --instance-ids "$PROD_INSTANCE_ID" \
      --parameters "$parameters" --timeout-seconds 120 --query Command.CommandId --output text)
    printf 'command_id=%s\n' "$command_id" >> "${GITHUB_OUTPUT:?}"
    printf 'Submitted PROD release %s as SSM command %s.\n' "$commit" "$command_id"
    ;;
  verify)
    command_id=${2:?Provide the SSM command ID}
    deadline=$((SECONDS + 1800))
    while (( SECONDS < deadline )); do
      if result=$("${aws[@]}" ssm get-command-invocation --command-id "$command_id" \
          --instance-id "$PROD_INSTANCE_ID" --output json 2>&1); then
        status=$(jq -er '.Status' <<< "$result")
        case "$status" in
          Success)
            jq -r '.StandardOutputContent' <<< "$result"
            jq -er '.StandardOutputContent | contains("LearnHub PROD UI, liveness and catalog checks passed.")' \
              <<< "$result" >/dev/null
            exit
            ;;
          Pending|InProgress|Delayed) ;;
          *)
            jq -r '.StandardOutputContent, .StandardErrorContent' <<< "$result"
            printf 'PROD deployment failed with SSM status %s.\n' "$status" >&2
            exit 1
            ;;
        esac
      elif [[ $result != *InvocationDoesNotExist* ]]; then
        printf '%s\n' "$result" >&2
        exit 1
      fi
      sleep 10
    done
    echo 'Timed out waiting for the PROD deployment and HTTP checks.' >&2
    exit 1
    ;;
  *)
    printf 'Usage: %s {preflight|deploy DIRECTORY|verify COMMAND_ID}\n' "$0" >&2
    exit 2
    ;;
esac
