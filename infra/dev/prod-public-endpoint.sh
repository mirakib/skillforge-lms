#!/bin/bash
set -euo pipefail

# Keep this helper outside the runner checkout. It accepts no arguments.
[[ $# == 0 ]] || exit 2
export PATH=/usr/bin:/bin
export AWS_PAGER=''
export AWS_CLI_AUTO_PROMPT=off

exec /usr/bin/aws ec2 describe-instances --region ap-southeast-1 \
    --filters 'Name=tag:Owner,Values=trainee-30255' 'Name=tag:Project,Values=learnhub' \
        'Name=instance-state-name,Values=running' \
    --query 'Reservations[].Instances[].{instance_id:InstanceId,address:PublicIpAddress}' \
    --output json --no-cli-pager --cli-connect-timeout 5 --cli-read-timeout 12
