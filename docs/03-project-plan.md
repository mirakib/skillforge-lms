# LearnHub Project Plan

**Version 2.0 · 18 December 2026 · Checkpoint 3 delivery update**

**Owner** Moshrekul Islam, DevOps engineer · **Start** 1 December 2026 · **Target end** 30 December 2026  
**Host region** AWS Asia Pacific (Singapore), `ap-southeast-1` · [Project Plan #659892](https://redmine.bjitgroup.com/issues/659892)

**Revision history** 0.3 (7 Dec), Checkpoint 1 plan. 2.0 (18 Dec), Checkpoint 3 results, current PROD schedule and cost, and Week 4 dependencies.

## 1. Executive summary

Put LearnHub’s course publishing, enrollment, and progress workflows into production. Build reproducible K3s environments, verify safe releases and recovery, and automate daily Databricks reporting. The Academy gains a platform it can operate and rebuild, with measurable service health and learning activity.

## 2. Scope and success metrics

| In scope | Out of scope |
| --- | --- |
| Free courses, text and linked video lessons, enrollment, progress, and in-app notices | Payments, quizzes, certificates, live classes, uploads, hosted video, and learner email |
| Local DEV, AWS PROD, CI/CD, monitoring, backups, security, reporting, handover, and teardown | Paid subscriptions, domains, and certificates |

- **Deployment** — Rebuild both environments from code and pass smoke tests across all five application workloads.
- **Release** — Promote one approved DEV image digest to PROD with zero failed rollback probes.
- **Availability** — Achieve ≥99% successful learner probes during agreed operating hours.
- **Recovery** — Restore PostgreSQL and MongoDB within 60 minutes with ≤24 hours of data loss.

Availability and recovery targets are proposed for engineering lead review. [BRD metrics](01-brd.md#7-non-functional--enterprise-compliance-requirements)

## 3. Milestones and timeline

| Phase / Milestone | Key Deliverable | Owner | Target Date | Dependencies |
| --- | --- | --- | --- | --- |
| W1 · Plan approval | Local Compose demo, BRD, WBS, Project Plan, TSD v1, Redmine hierarchy, Databricks sample | DevOps | 4 Dec | Local stack and workspace |
| W2 · Platform live | Rebuild evidence and smoke tests for K3s DEV and Singapore PROD | DevOps | 11 Dec | W1 approval, AWS access, images |
| W3 · Safe releases | Approved promotion, rollback, dashboard, delivered alert, measured service level | DevOps | 18 Dec | Healthy environments, approval window |
| W4 · Operational readiness | Restore and security evidence, daily report with duplicate-free replay, cost and handover documents | DevOps | 24 Dec | Backups, reporting job, release evidence |
| Release package | Declaration and slides | DevOps | 24 Dec, 17:00 BDT | Verified versions and results |
| Freeze and handover | Feature freeze, release tag, live demo, cleanup proof, reflection | DevOps | 28–30 Dec, provisional | Confirmed slot and frozen build |

| Milestone progress | Evidence and dependency |
| --- | --- |
| **Checkpoint 1** | The Databricks sample and the local Compose smoke test passed on 7 Dec. Confirm engineering lead approval in the review record. [Evidence #659900](https://redmine.bjitgroup.com/issues/659900) |
| **Checkpoint 2** | The DEV and PROD workload, deployment and rebuild evidence is on the project wiki. [Checkpoint 2 Evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_2_Evidence) |
| **Checkpoint 3** | The published evidence covers same-digest promotion, DEV rollback, and Grafana operations. The demonstration task is resolved. Check the notification artifact, full-window PROD SLI and reviewer decisions in their source records. [Checkpoint 3 Evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_3_Evidence) · [Demo #660818](https://redmine.bjitgroup.com/issues/660818) |
| **Checkpoint 4** | Build on the captured backup and one-time data path. The remaining proof includes isolated restore, scoped security tests, scheduled enrollment export and Databricks load, report replay, and updated cost and operating documentation. [Week 4 WBS](02-wbs.md#week-4--prove-operational-readiness-and-complete-the-client-handover) |

Use 24 Dec as the working submission deadline and confirm the presentation slot before freeze. [Milestone references](02-wbs.md#release-and-handover-milestone-references)

## 4. Roles and RACI

| Workstream | Responsible | Accountable | Consulted | Informed |
| --- | --- | --- | --- | --- |
| Scope and checkpoints | DevOps | Engineering lead | Instructor | Operator |
| Platform and PROD release | DevOps | Engineering lead | Operator | Instructor |
| Reporting and recovery | DevOps | DevOps | Instructor, operator | Engineering lead |
| Handover and teardown | DevOps | Engineering lead | Operator | Instructor |

## 5. Budget and resources

**Staffing** — One delivery engineer, **141.5 planned hours**. **Delivery tools** — K3s, Terraform, and GitHub Actions. [WBS estimates](02-wbs.md#delivery-epics)

**AWS spending ceiling** — Under **USD 10** through teardown, including applicable tax. PROD is configured to run **09:00–17:00 Asia/Dhaka** on weekdays with holidays excluded. Run routine testing in local DEV. The original estimate below used four hours per workday plus eight hours for demos and recovery. Use dated AWS usage for the latest projection. [PROD scheduler](../infra/terraform/environments/prod/schedules.tf)

| Resource | Basis | USD |
| --- | --- | ---: |
| EC2 and public IPv4 | One Singapore `t3a.medium` in Standard CPU credit mode, 64 hours × $0.0522. [EC2](https://aws-pricing.com/t3a.medium.html) · [IPv4](https://aws.amazon.com/vpc/pricing/) | 3.34 |
| EBS, S3, and ECR | 30 GB gp3 and 3 GB images for 22 days, 10 GB S3 for 24 days plus requests. [gp3](https://vmprices.com/aws/ap-southeast-1/) · [S3](https://cloud-credits.org/prices/s3) · [ECR](https://aws.amazon.com/ecr/pricing/) | 2.44 |
| CloudWatch | One dashboard and aggregate alarm from 14–30 Dec, with seven-day retention and up to 250 MB ingested. [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/) | 2.30 |
| Notifications and transfer | Low-volume SNS and outbound traffic allowance. [SNS](https://aws.amazon.com/sns/pricing/) · [EC2 transfer](https://aws.amazon.com/ec2/pricing/on-demand/#Data_Transfer) | 0.22 |
| Local VM and Databricks Free Edition | Existing capacity, no incremental subscription | 0.00 |
| Contingency | Reserve for tax and usage variance against the $8.30 subtotal | 1.20 |
| **Original total through teardown** | **7 Dec planning estimate including reserve** | **9.50** |

| 18 December cost review | USD or elapsed time |
| --- | ---: |
| Project-tagged Cost Explorer charges at the cutoff | $3.02649 |
| Estimated cost through the same cutoff, accounting for billing lag | $3.86496 |
| Observed EC2 running time | 59 h 05 m 06 s |
| Observed running time outside the planned operating window | 13 h 53 m 44 s |

The two cost amounts cover overlapping usage. The comparison was collected at **18:35 Asia/Dhaka on 18 December**. Compute, public IPv4 and storage are the main forecast inputs. Grafana Cloud Free is the monitoring baseline. Refresh the projection before extending runtime or committing to a final total. [Midweek cost and shutdown #660814](https://redmine.bjitgroup.com/issues/660814) · [Second cost check #660831](https://redmine.bjitgroup.com/issues/660831)

## 6. Top risks and mitigation

| Risk | Impact (H/M/L) | Mitigation Action | Owner |
| --- | --- | --- | --- |
| Singapore access or quota blocks PROD | H | Verify regional permissions and inventory existing resources before provisioning. | DevOps |
| Single PROD node fails or saturates | H | Measure headroom, verify restart, and rehearse restore. | DevOps |
| PROD runner loses its private API connection or EC2 is replaced | H | Check the Session Manager tunnel and `PROD_INSTANCE_ID`. Preflight resolves the current public address for the smoke checks. | DevOps |
| Alert or SLI evidence is incomplete at handover | M | Check the delivered alert record, effective retention and complete external sample output against the acceptance criteria. | DevOps |
| Export misses shutdown or Databricks quota | M | Export earlier, retain raw data, and test replay. | DevOps |
| 24 Dec has 21.5 hours scheduled | H | Advance release prep and confirm the presentation slot. | Engineering lead |
| Extra runtime or charges exceed budget | H | Check the forecast before extending PROD hours. Shift optional work to local DEV. | DevOps |

## 7. Governance and cadence

- **Weekly** — Review live evidence and decisions with the engineering lead at each checkpoint.
- **Daily** — Update Redmine status, blockers, and time. Link GitHub commits and evidence.
- **Cost** — Track runtime daily, review Cost Explorer twice weekly, and stop PROD outside scheduled windows.
- **Scope changes** — Record schedule, cost, and acceptance impacts in Redmine. Engineering lead approves changes.
