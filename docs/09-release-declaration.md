# LearnHub Release Declaration · v1.0.0

**Version 1.0 · 24 December 2026 · Verified DEV and PROD deployment**

| Control | Value |
|---|---|
| Release | Git tag [`v1.0.0`](https://github.com/mirakib/skillforge-lms/tree/v1.0.0) |
| Source and chart revision | `60a3038f678152bc0a50e4136b34baee4722bc16` |
| Deployment | GitHub Actions run `51559695242`, attempt **3**, finished **16:31:49 Asia/Dhaka** |
| Operator record | [Release declaration task #660850](https://redmine.bjitgroup.com/issues/660850) · [Final release submission #660851](https://redmine.bjitgroup.com/issues/660851) |

## What is deployed

| Area | Verified configuration |
|---|---|
| DEV | Ubuntu WSL2, single-node K3s `v1.37.3+k3s1`, Argo CD Core `v3.6.6`, namespace `learnhub-dev`. PVCs use `local-path`. Argo `Synced / Healthy` on the declared revision. |
| PROD | `t3a.medium` in Singapore `ap-southeast-1`, single-node K3s `v1.37.3+k3s1`, Helm `v4.3.3` and Argo CD Core `v3.6.6`, namespace `learnhub-prod`. PVCs use `learnhub-local-retain`. Argo `Synced / Healthy` on the declared revision. |
| Access | Traefik routes approved source ranges to the frontend on HTTP. The EC2 public IP can change after a stop/start. The verifier resolves the current IP and uses Session Manager for private Kubernetes access. |
| Data services | PostgreSQL `17.12` custom Debian build preserves the PostgreSQL major version, MongoDB 8 series, RabbitMQ, and the five app images are pinned below. PostgreSQL bootstrap revision `50985867544001`. |
| Monitoring | Alloy, Node Exporter and kube-state-metrics in both clusters, with managed Prometheus and Loki in Grafana Cloud. Monitoring app revisions are managed separately. |
| Data jobs | PROD CronJobs `learnhub-enrollment-export` and `learnhub-database-backup`. The separate job image is pinned in the PROD record. Databricks runs the Unity Catalog validator and scheduled Delta loader. |

Both records and the published manifest contain these same **eight** image digests. Their ECR repository names use `trainee-30255-learnhub-ecr-<workload>` in `ap-southeast-1`. The release reused the verified image bytes from `v0.9.3`.

| Workload | SHA-256 digest |
|---|---|
| `frontend` | `sha256:249c7027f89adab17be1331c103ae2a4d63ab16a1d4ce3afdacabb313ada8900` |
| `users` | `sha256:099fbd56368213031bc2ab3062ad97cd4df119eb018d14d6003f49e63b6b010d` |
| `courses` | `sha256:216aae5ef0689b20484cfe6160dc7d78ab75ea4051af8dda26918277ebb42482` |
| `enrollments` | `sha256:6ec482bc2d628ec2d0298befe2f3ab35f7b49b2c937acbad1d2edb422d29e897` |
| `notifications` | `sha256:924d5d9bbe3d0f2c86d4e2df3b1e632aa8d6f0449dc95c6d0df9523083925527` |
| `postgres` | `sha256:21db244cc0dc3daf7dbe04c519145ebde8aa3f85bf35b3fe28385d5a2d2eb091` |
| `mongodb` | `sha256:e8db29510400822a0298fcf53119e5ede0bfdf5ad9ddce4eb336d5e2089ef8fb` |
| `rabbitmq` | `sha256:db18b452ed3c94cc077355f9e7621c281ab7098a66ef061d9890d05e649d211c` |

The PROD-only `data-jobs` image at release verification was `sha256:e993477e3ff63ac412b80289c6e38e26652a593f4ab9b9f52b24a324f6beea63`. Review the immutable [DEV record](https://github.com/mirakib/skillforge-lms/blob/f971fd94da3a8b95daf8ed850f02089472cf2686/infra/gitops/releases/dev.json) and [PROD record](https://github.com/mirakib/skillforge-lms/blob/f971fd94da3a8b95daf8ed850f02089472cf2686/infra/gitops/releases/production.json).

## Verification and results

| Check | Recorded result |
|---|---|
| DEV | Preflight and the instructor-to-student deployment smoke passed. Argo matched the expected revision and image digests. [DEV verification](https://github.com/mirakib/skillforge-lms/actions/runs/51559695242/job/159369207466) |
| PROD | Promoted after DEV verified. Argo, workload images, and HTTP checks for `/`, `/health/live`, `/api/courses/catalog` passed. [PROD verification](https://github.com/mirakib/skillforge-lms/actions/runs/51559695242/job/159371654073) |
| Sources and SBOMs | The dependency and secret scan outputs were empty. The source scan reported **five warnings** and passed the gate. Release artifacts contain the manifest and **eight CycloneDX SBOMs**. [Publishing run and artifacts](https://github.com/mirakib/skillforge-lms/actions/runs/51559695242/attempts/3) |
| Container findings | **0 critical, 144 high, 420 medium, 303 low and 58 unknown** across the eight image reports, counted per image. The same finding can appear in more than one image. High findings by image: Courses 20, Enrollments 20, Frontend 3, MongoDB 53, Notifications 1, PostgreSQL 23, RabbitMQ 4, Users 20. [Image-check artifact](https://github.com/mirakib/skillforge-lms/actions/runs/51559695242/artifacts/17757720938) |
| Availability | Controlled PROD rollback drill had **461 successful and 0 failed public catalog requests** in its logged window. The documented objective is **99.0% across 480 eligible external minute slots** on an approved working day. The retained evidence reviewed here does not establish that full-window result. [Measurement procedure](service-level-target-and-signals.md#learner-availability) · [SLI task #660808](https://redmine.bjitgroup.com/issues/660808) |
| Recovery | Isolated database restore **5m 19s**, recovery point **~4h 11m** old, **166** matching records. Controlled PROD rollback **~2m 52s** after failed candidate verification. [Recovery report](07-recovery.md) |
| Data operations | Scheduled 24 December backup manifest was present. The 24 December export had a validation receipt, and Databricks load was successful. [Scheduled loader run](https://dbc-9e65404d-a1d6.cloud.databricks.com/?o=7474645105769158#job/155838253290399/run/568576681438738) |
| AWS cost | **$5.13** posted at the second check, **$12.23** modeled normal month, **$0.52** modeled eight-hour presentation day. Refer to the report for billing lag, estimates and tax assumptions. [AWS Cost Report](08-cost-report.md) |
| Christmas shutdown | EC2 inventory confirmed `stopped` after the release. State transition time **24 December, 17:00:26 Asia/Dhaka**. [Shutdown and review #660847](https://redmine.bjitgroup.com/issues/660847) |

## Known issues and recovery point

- Attempts 1 and 2 of the release stopped at DEV preflight. Attempt 1 hit a login **504**. Attempt 2 hit an enrollment **502** after a readiness **503**. Both stopped before promoting either environment. Attempt 3 passed the full DEV smoke and PROD verification. The underlying cause of every DEV latency spike remains open. Keep the existing gates.
- PROD is a single scheduled EC2 node with local volumes and approved source ranges. Workday stops are expected. Restore and rollback cover different failure paths. Revert only against a compatible database, and keep the last verified backup outside the teardown boundary. [Operations Runbook](06-runbook.md)
- The prior verified application release was `v0.9.3` at `79794e7b527d9263a2b0503734adccfd010c3d21`. Use the last healthy per-environment GitOps record and verify it against runtime state during recovery.
- Residual audit items include tighter ECR publishing access, confirming effective Grafana retention, and recording a scored full-window external SLI. [Security audit #660841](https://redmine.bjitgroup.com/issues/660841)

[Final Technical Specification](04-technical-specification.md) · [Checkpoint 4 evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_4_Evidence)
