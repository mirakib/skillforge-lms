# LearnHub AWS Cost Report

**Version 1.0 · 24 December 2026 · Checkpoint 4**

**Task** [#660842 · W4-S3-T3](https://redmine.bjitgroup.com/issues/660842)

**Second check** 24 Dec 2026, 10:13:36 Asia/Dhaka (04:13:36 UTC)

**Scope** AWS costs matching both project tags `Owner=trainee-30255` and `Project=learnhub`. Billing covers all regions. The PROD inventory and EC2 runtime checks cover Singapore (`ap-southeast-1`). All amounts are USD.

## Summary

| Measure | Result |
| --- | --- |
| Posted project cost at the second check | **$5.13** |
| Increase from the 21 December check | $1.32 |
| Modeled usage through the 24 December morning cutoff | **$5.98** |
| Estimated full day, 24 December | $0.52 |
| Estimated full 8-hour presentation day | $0.52 |
| Forecast project total with teardown on 28–30 December | **$7.17–$8.20** |
| Normal month with the configured 8-hour workday | $12.23 |

The posted total and the usage estimate cover overlapping periods. The project ceiling is **$10 through teardown including applicable tax**. The forecasts use project-tagged amounts and pre-tax usage rates. The export returned no attributable tax or credit lines for these tags, so the final invoice may differ. [Project budget](03-project-plan.md)

**24 December shutdown observation.** EC2 inventory showed the PROD instance stopped, with its state transition recorded at **17:00:26 Asia/Dhaka**. The posted cost figures above remain the morning billing snapshot. [Shutdown and review task #660847](https://redmine.bjitgroup.com/issues/660847)

## Two dated Cost Explorer checks

| Check | Captured in Asia/Dhaka | Posted USD | Billed EC2 hours | Latest compute date (UTC) |
| --- | --- | --- | --- | --- |
| 21 December · #660840 | 21 Dec 2026, 19:01:36 | $3.8121986942 | 59.669720 | 2026-12-18 |
| 24 December · #660842 | 24 Dec 2026, 10:13:36 | $5.1297225382 | 82.148055 | 2026-12-23 |
| Change |  | $1.3175238440 | 22.478335 |  |

EC2 compute and gp3 account for **$1.30485 of the $1.31752 increase**. Cost Explorer now reports $0.55428 for 21 December UTC. The first check had no matching rows for that date. The second check shows partial recent charges and no rows for 24 December at the cutoff. AWS marked the days with reported charges as estimated. [AWS Cost Explorer refresh timing](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)

## Costs by AWS service and charge type

| Service / component | Cost driver | 21 Dec posted | 24 Dec posted | Increase | Modeled through cutoff |
| --- | --- | --- | --- | --- | --- |
| EC2 compute | Linux t3a.medium runtime | $2.81641 | $3.87739 | $1.06098 | $4.20604 |
| Amazon EBS | gp3 storage billed under EC2 – Other | $0.96750 | $1.21137 | $0.24387 | $1.28765 |
| Amazon VPC | Dynamic public IPv4 | — | — | — | $0.44556 |
| Amazon ECR | Private image storage and transfer | $0.02318 | $0.03085 | $0.00767 | $0.03162 |
| Amazon S3 | Object storage, requests and S3 transfer | $0.00212 | $0.00276 | $0.00064 | $0.00278 |
| EC2 data transfer | Transfer lines under EC2 Compute and EC2 – Other | $0.00298 | $0.00735 | $0.00437 | $0.00749 |
| Amazon EventBridge | Scheduled invocations billed as CloudWatch Events | $0.00000 | $0.00000 | $0.00000 | $0.00000 |
| Other tagged usage | Remaining Cost Explorer lines | $0.00000 | $0.00000 | $0.00000 | $0.00000 |
| **Total** |  | **$3.81220** | **$5.12972** | **$1.31752** | **$5.98113** |

Project billing shows **82.148055 EC2 hours**, **12.618481 GB-month of gp3**, **0.308533 GB-month of ECR storage**, and **17 EventBridge invocations**. S3 metered 370 Tier 1 and 2,201 Tier 2 requests. The IPv4 dash means no tagged billing line appeared. The estimate prices the observed dynamic address. The audit found zero tagged Elastic IP allocations, zero tagged snapshots and zero active NAT gateways in the inspected VPC. [AWS public IPv4 pricing](https://aws.amazon.com/vpc/pricing/)

The modeled total is **$0.8514** above the posted total. The main differences are **$0.4456** of estimated IPv4, **$0.3287** of compute and **$0.0763** of gp3. The largest EC2 transfer line was `APS1-APS3-AWS-Out-Bytes` at **$0.00551**. Total billed EC2 transfer remained below one cent.

## Daily posted cost

Dates in this table are **UTC**. A dash means Cost Explorer returned no matching rows at the cutoff. The Other column includes transfer, EventBridge and any remaining lines. Subtotals use unrounded amounts.

| UTC date | EC2 | gp3 | ECR | S3 | Other | Total | AWS status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | — | — | — | — | — | — | No rows |
| 2026-12-01 | — | — | — | — | — | — | No rows |
| 2026-12-02 | — | — | — | — | — | — | No rows |
| 2026-12-03 | — | — | — | — | — | — | No rows |
| 2026-12-04 | — | — | — | — | — | — | No rows |
| 2026-12-05 | — | — | — | — | — | — | No rows |
| 2026-12-06 | — | — | — | — | — | — | No rows |
| 2026-12-07 | $0.00000 | $0.00000 | $0.00000 | $0.00008 | $0.00000 | $0.00008 | Estimated |
| 2026-12-08 | — | — | — | — | — | — | No rows |
| 2026-12-09 | — | — | — | — | — | — | No rows |
| 2026-12-10 | $0.37979 | $0.07355 | $0.00082 | $0.00089 | $0.00004 | $0.45509 | Estimated |
| 2026-12-11 | $0.37772 | $0.09290 | $0.00216 | $0.00032 | $0.00004 | $0.47314 | Estimated |
| 2026-12-12 | $0.00000 | $0.09290 | $0.00216 | $0.00000 | $0.00000 | $0.09506 | Estimated |
| 2026-12-13 | $0.03463 | $0.08606 | $0.00113 | $0.00051 | $0.00035 | $0.12267 | Estimated |
| 2026-12-14 | $0.37743 | $0.09290 | $0.00160 | $0.00000 | $0.00021 | $0.47214 | Estimated |
| 2026-12-15 | $0.57391 | $0.09290 | $0.00257 | $0.00002 | $0.00003 | $0.66944 | Estimated |
| 2026-12-16 | $0.00000 | $0.09290 | $0.00257 | $0.00000 | $0.00000 | $0.09547 | Estimated |
| 2026-12-17 | $0.57996 | $0.09176 | $0.00262 | $0.00017 | $0.00040 | $0.67491 | Estimated |
| 2026-12-18 | $0.49298 | $0.09290 | $0.00271 | $0.00010 | $0.00190 | $0.59058 | Estimated |
| 2026-12-19 | $0.00000 | $0.09290 | $0.00271 | $0.00000 | $0.00000 | $0.09561 | Estimated |
| 2026-12-20 | $0.00000 | $0.09290 | $0.00271 | $0.00003 | $0.00000 | $0.09564 | Estimated |
| 2026-12-21 | $0.45669 | $0.09290 | $0.00271 | $0.00030 | $0.00168 | $0.55428 | Estimated |
| 2026-12-22 | $0.38620 | $0.09290 | $0.00306 | $0.00028 | $0.00148 | $0.48393 | Estimated |
| 2026-12-23 | $0.21809 | $0.03097 | $0.00134 | $0.00006 | $0.00121 | $0.25166 | Estimated |
| 2026-12-24 | — | — | — | — | — | — | No rows |

## Weekly totals

| Week | Posted cost (UTC dates) | Observed EC2 runtime (Dhaka dates) |
| --- | --- | --- |
| 30 Nov–6 Dec | $0.00000 | 0 h 00 m 00 s |
| 7 Dec–13 Dec | $1.14605 | 16 h 47 m 13 s |
| 14 Dec–20 Dec | $2.69380 | 42 h 53 m 43 s |
| 21 Dec–24 Dec | $1.28986 | 29 h 25 m 44 s |
| **Project total** | **$5.12972** | **89 h 06 m 40 s** |

The week ending 24 December is a partial week. AWS billing and local operational records use the time zones shown in their respective columns.

## EC2 runtime and cost controls

CloudTrail recorded **89 h 06 m 40 s** of compute across **20 sessions** and **three successive PROD instance IDs**. Of that, **20 h 08 m 42 s** was outside the scheduled window, worth about **$1.05** in modeled compute and IPv4. CloudTrail timestamps record API actions. Billable instance state can differ slightly from those elapsed times. [EC2 instance state and billing](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)

| Reporting day (Dhaka) | Observed runtime |
| --- | --- |
| 10 Dec | 8 h 02 m 57 s |
| 11 Dec | 8 h 00 m 12 s |
| 12 Dec | 0 h 00 m 00 s |
| 13 Dec | 0 h 44 m 04 s |
| 14 Dec | 7 h 59 m 50 s |
| 15 Dec | 12 h 09 m 44 s |
| 16 Dec | 0 h 00 m 00 s |
| 17 Dec | 12 h 17 m 23 s |
| 18 Dec | 10 h 26 m 46 s |
| 19 Dec | 0 h 00 m 00 s |
| 20 Dec | 0 h 00 m 00 s |
| 21 Dec | 9 h 40 m 41 s |
| 22 Dec | 8 h 11 m 05 s |
| 23 Dec | 10 h 21 m 12 s |
| 24 Dec | 1 h 12 m 46 s |

| Session since first cutoff (Dhaka) | Start | Stop / cutoff | Start source | End source |
| --- | --- | --- | --- | --- |
| 21 Dec | 20:02:20 | 21:43:25 | StartInstances (IAM user) | StopInstances (IAM user) |
| 22 Dec | 09:00:50 | 17:00:26 | StartInstances (EventBridge Scheduler) | StopInstances (EventBridge Scheduler) |
| 22 Dec | 19:52:48 | 20:04:17 | StartInstances (IAM user) | StopInstances (IAM user) |
| 23 Dec | 09:00:50 | 12:38:15 | StartInstances (EventBridge Scheduler) | StopInstances (IAM user) |
| 23 Dec | 14:01:55 | 17:00:26 | StartInstances (IAM user) | StopInstances (EventBridge Scheduler) |
| 23 Dec | 18:21:26 | 22:06:42 | StartInstances (IAM user) | StopInstances (IAM user) |
| 24 Dec | 09:00:50 | 10:13:36 | StartInstances (EventBridge Scheduler) | Still running at collection cutoff |

- Live schedules use **09:00 start** and **17:00 stop**, Monday–Friday in Asia/Dhaka, with 16 and 25 December excluded. The next configured segment begins 26 December and first runs on Monday, 28 December.
- On 23 December the scheduled stop succeeded at **17:00:26**. A manual restart at **18:21:26** ran until **22:06:42** and added **3 h 45 m 16 s**.
- On 24 December the scheduler started PROD at **09:00:50**. The node was running at the morning collection. The 17:00 stop is an input to the estimate.

## Cost model and retention

| Resource | Verified or modeled basis |
| --- | --- |
| EC2 | One current Linux `t3a.medium` in Standard credit mode. Singapore AWS Price List rate $0.0472/h. |
| Public IPv4 | One dynamic address when the node runs, modeled at $0.005/h. |
| EBS | One encrypted 30 GiB gp3 root volume with 3,000 IOPS and 125 MiB/s. Rate $0.096/GiB-month. December is prorated over 744 hours. Historic root volume end times use the associated EC2 termination as a proxy. |
| ECR | 23 image records in 9 repositories, 1,341,324,478 bytes summed. The $0.10/GB-month forecast uses current image sizes as a proxy and may count shared layers more than once. |
| S3 and EC2 transfer | Forward estimate uses average daily tagged spend from 16–22 December. The historical estimate carries posted costs and adds an allowance for the portion of 24 December UTC with no billing rows. |

| S3 bucket suffix | Current objects | Current object bytes |
| --- | --- | --- |
| s3-backup | 30 | 207,582 |
| s3-data-raw | 4 | 5,892 |
| s3-iac-state | 1 | 221,372 |
| **Total** | **35** | **434,846** |

The forecast keeps storage, images, backups, raw data and Terraform state through the modeled teardown. The S3 object inventory covers current objects. An EC2 stop interrupts compute and dynamic IPv4 usage. Storage still incurs charges until the resources are removed. [Amazon EBS pricing](https://aws.amazon.com/ebs/pricing/) · [Amazon ECR pricing](https://aws.amazon.com/ecr/pricing/)

## Forecast for today and final presentation

At the cutoff, 24 December had **1 h 12 m 46 s** of observed EC2 runtime. The model adds **6 h 46 m 24 s** through the planned stop, giving **7 h 59 m 10 s** for the day. The presentation-day column assumes an 8-hour demo within the regular schedule and a full day of retained storage.

| Service or charge | 24 Dec forecast | Stopped day | 8-hour presentation day |
| --- | --- | --- | --- |
| EC2 compute | $0.3769 | $0.0000 | $0.3776 |
| Amazon VPC | $0.0399 | $0.0000 | $0.0400 |
| Amazon EBS | $0.0929 | $0.0929 | $0.0929 |
| Amazon ECR | $0.0043 | $0.0043 | $0.0043 |
| Amazon S3 | $0.0001 | $0.0001 | $0.0001 |
| EC2 data transfer | $0.0008 | $0.0008 | $0.0008 |
| **Total** | **$0.5150** | **$0.0981** | **$0.5157** |

| Scenario | EC2 hours after cutoff | Retention after cutoff | Project total before tax | Pre-tax headroom to $10 |
| --- | --- | --- | --- | --- |
| 28 Dec · presentation | 14.77 h | 4.28 days | $7.17 | $2.83 |
| 29 Dec · presentation | 22.77 h | 5.28 days | $7.69 | $2.31 |
| 30 Dec · workbook handover | 30.77 h | 6.28 days | $8.20 | $1.80 |
| 31 Dec · retained through month-end | 38.77 h | 7.57 days | $8.75 | $1.25 |

The 28 and 29 December scenarios match the alternative presentation dates. The 30 December scenario matches the workbook handover. Each assumes no compute on 25–27 December, scheduled operation on intervening weekdays, and same-day teardown at 17:00 Dhaka. The month-end scenario keeps storage through 00:00 on 1 January Asia/Dhaka. The estimated presentation-day cost is already included in each cumulative scenario. One extra EC2 hour adds **$0.0522**. One extra stopped day of storage and typical requests adds about **$0.0981**. [Handover milestone references](02-wbs.md#release-and-handover-milestone-references)

## Normal monthly run rate

| 22-workday scenario | EC2 hours | EC2 compute | Public IPv4 | gp3 | ECR, S3 & transfer | Monthly total |
| --- | --- | --- | --- | --- | --- | --- |
| Configured 8-hour workdays | 176 | $8.31 | $0.88 | $2.88 | $0.16 | **$12.23** |
| Original 4-hour budget assumption | 88 | $4.15 | $0.44 | $2.88 | $0.16 | **$7.64** |

The current 8-hour schedule puts a full month's operating cost above the $10 project ceiling. The December handover projection reflects the shorter project period and the modeled teardown.

## Embedded billing evidence

The dated exports used `aws ce get-cost-and-usage` with `DAILY` granularity, `UnblendedCost` and `UsageQuantity`, grouped by `SERVICE` and `USAGE_TYPE`. Filters required both project tags shown in the scope. The first request covered `2026-11-30` through `2026-12-22` exclusive. The second covered `2026-11-30` through `2026-12-25` exclusive. The following are the raw-precision charges by AWS service label.

| AWS service | 21 Dec USD | 24 Dec USD |
| --- | --- | --- |
| Amazon EC2 Container Registry (ECR) | 0.0231815845 | 0.0308532812 |
| Amazon Elastic Compute Cloud - Compute | 2.8164238079 | 3.8774012199 |
| Amazon Simple Storage Service | 0.0021211159 | 0.0027571662 |
| CloudWatch Events | 0.0000000000 | 0.0000000000 |
| EC2 - Other | 0.9704721859 | 1.2187108709 |
| **Total** | **3.8121986942** | **5.1297225382** |

| Dated Cost Explorer output | SHA-256 |
| --- | --- |
| 21 December | `328e2cde8c207304e28f981e60b9ada12d886aa7caf3afa073b89989987e53c4` |
| 24 December | `dda10c7e3a836276d5d15d2722fe79c9b5bd3cbfdd6c9c0a27e56b99dfed5250` |

The forward calculation uses **modeled cost at cutoff + remaining runtime × (compute + IPv4 hourly rates) + days retained × daily storage and low-volume request/transfer estimate**. Date, week, AWS service and charge-type totals all reconcile before formatting.
