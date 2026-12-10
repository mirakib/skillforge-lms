locals {
  holidays       = sort(tolist(var.schedule.excluded_dates))
  offset_parts   = var.schedule.utc_offset == "Z" ? ["0", "0"] : split(":", substr(var.schedule.utc_offset, 1, -1))
  offset_sign    = startswith(var.schedule.utc_offset, "-") ? -1 : 1
  offset_minutes = local.offset_sign * (60 * tonumber(local.offset_parts[0]) + tonumber(local.offset_parts[1]))

  # Scheduler returns window boundaries in UTC. Use the same format in configuration.
  holiday_midnights_utc = [
    for day in local.holidays : timeadd("${day}T00:00:00Z", "${- local.offset_minutes}m")
  ]

  # Bound recurring schedules on both sides of each excluded local calendar day.
  schedule_windows = {
    for index in range(length(local.holidays) + 1) :
    (index == 0 ? "initial" : "after-${local.holidays[index - 1]}") => {
      start = index == 0 ? null : timeadd(local.holiday_midnights_utc[index - 1], "24h")
      end   = index == length(local.holidays) ? null : local.holiday_midnights_utc[index]
    }
  }
  available_schedule_windows = {
    for key, window in local.schedule_windows : key => window
    if window.end == null ? true : (
      timecmp(window.end, plantimestamp()) > 0 &&
      (window.start == null ? true : timecmp(window.start, window.end) < 0)
    )
  }
  schedule_actions = {
    start = { hour = var.schedule.start_hour, api = "startInstances" }
    stop  = { hour = var.schedule.stop_hour, api = "stopInstances" }
  }
  schedules = {
    for pair in setproduct(keys(local.available_schedule_windows), keys(local.schedule_actions)) :
    "${pair[1]}-${pair[0]}" => merge(local.available_schedule_windows[pair[0]], local.schedule_actions[pair[1]])
  }
}

resource "aws_scheduler_schedule_group" "workday" {
  name = "${local.prefix}-schedule-workday"
  tags = { Name = "${local.prefix}-schedule-workday" }
}

data "aws_iam_policy_document" "scheduler_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["scheduler.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [var.aws_account_id]
    }

    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_scheduler_schedule_group.workday.arn]
    }
  }
}

resource "aws_iam_role" "scheduler" {
  name                 = "${local.prefix}-role-scheduler"
  assume_role_policy   = data.aws_iam_policy_document.scheduler_trust.json
  permissions_boundary = local.boundary_arn
  tags                 = { Name = "${local.prefix}-role-scheduler" }
}

data "aws_iam_policy_document" "scheduler" {
  statement {
    actions   = ["ec2:StartInstances", "ec2:StopInstances"]
    resources = [module.node.arn]

    condition {
      test     = "StringEquals"
      variable = "ec2:ResourceTag/Owner"
      values   = [module.naming.tags.Owner]
    }
  }
}

resource "aws_iam_role_policy" "scheduler" {
  name   = "${local.prefix}-policy-scheduler"
  role   = aws_iam_role.scheduler.name
  policy = data.aws_iam_policy_document.scheduler.json
}

resource "aws_scheduler_schedule" "workday" {
  for_each = local.schedules

  name                         = "${local.prefix}-schedule-${each.key}"
  group_name                   = aws_scheduler_schedule_group.workday.name
  state                        = var.schedule.enabled ? "ENABLED" : "DISABLED"
  schedule_expression          = "cron(0 ${each.value.hour} ? * MON-FRI *)"
  schedule_expression_timezone = var.schedule.timezone
  start_date                   = each.value.start
  end_date                     = each.value.end

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = "arn:${local.partition}:scheduler:::aws-sdk:ec2:${each.value.api}"
    role_arn = aws_iam_role.scheduler.arn
    input    = jsonencode({ InstanceIds = [module.node.id] })

    retry_policy {
      maximum_event_age_in_seconds = 300
      maximum_retry_attempts       = 2
    }
  }

  depends_on = [aws_iam_role_policy.scheduler]
}
