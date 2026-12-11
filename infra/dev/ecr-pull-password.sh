#!/bin/bash
set -euo pipefail

# Install this helper outside the checkout and allow the runner to call it
# as the existing AWS operator account, with no command arguments.
[[ $# == 0 ]] || exit 2
export PATH=/usr/bin:/bin
export AWS_PAGER=''
export AWS_REGION=ap-southeast-1

account=$(/usr/bin/aws sts get-caller-identity --query Account --output text)
[[ $account =~ ^[0-9]{12}$ ]] || exit 1
policy=$(cat <<EOF
{"Version":"2012-10-17","Statement":[
  {"Effect":"Allow","Action":"ecr:GetAuthorizationToken","Resource":"*"},
  {"Effect":"Allow","Action":["ecr:BatchCheckLayerAvailability","ecr:BatchGetImage","ecr:GetDownloadUrlForLayer"],
   "Resource":"arn:aws:ecr:$AWS_REGION:$account:repository/trainee-30255-learnhub-ecr-*"}
]}
EOF
)
session=$(/usr/bin/aws sts assume-role \
  --role-arn "arn:aws:iam::$account:role/trainee-30255-learnhub-role-operator" \
  --role-session-name learnhub-dev-ecr-pull --duration-seconds 900 --policy "$policy" \
  --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text)
IFS=$'\t' read -r aws_key aws_secret aws_token <<< "$session"
AWS_ACCESS_KEY_ID="$aws_key" AWS_SECRET_ACCESS_KEY="$aws_secret" AWS_SESSION_TOKEN="$aws_token" \
  /usr/bin/aws ecr get-login-password
