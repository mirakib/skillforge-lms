# LearnHub Work Breakdown Structure

**Version 2.1 · 24 December 2026 · Checkpoint 4 and Week 5 handover**

This revision reconciles the LearnHub WBS against the authenticated Redmine issue export on **24 December 2026 at 14:41 Asia/Dhaka**. It covers **five epics, 18 stories and 66 tasks**. Redmine supplies issue IDs, current titles, parent links, planned dates and task estimates. The planning dependency column retains the workbook sequence, with renamed tasks mapped to their new WBS IDs.

Epic and story rollups use the sum of task estimates. Redmine records **8 h** on W5-S1 separately from its **4.5 h** of itemized tasks. Issue dates represent the current tracker plan. The handbook and confirmed presentation slot govern the actual milestones.

Source workbook `LearnHub-WBS.xlsx` · [LearnHub Redmine project](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255)

## Delivery epics

| WBS · Redmine | Epic | Planned start | Planned due | Est. h | Checkpoint |
| --- | --- | --- | --- | ---: | --- |
| `W1` · [#659834](https://redmine.bjitgroup.com/issues/659834) | Establish the project baseline and demonstrate LearnHub locally | 1 Dec | 4 Dec | 26.8 | Checkpoint 1 · 4 Dec |
| `W2` · [#660711](https://redmine.bjitgroup.com/issues/660711) | Build reproducible K3s environments for local DEV and AWS PROD | 7 Dec | 11 Dec | 37.1 | Checkpoint 2 · 11 Dec |
| `W3` · [#660767](https://redmine.bjitgroup.com/issues/660767) | Demonstrate safe production releases and service observability | 14 Dec | 18 Dec | 33 | Checkpoint 3 · 18 Dec |
| `W4` · [#660768](https://redmine.bjitgroup.com/issues/660768) | Prove operational readiness and complete the client handover | 21 Dec | 24 Dec | 38.33 | Checkpoint 4 · 24 Dec |
| `W5` · [#664665](https://redmine.bjitgroup.com/issues/664665) | Project Handover and Resource Cleanup | 24 Dec | 29 Dec | 4.5 | Presentation and resource cleanup |

## Checkpoint and handover schedule reconciliation

| Redmine change | Current placement |
| --- | --- |
| New handover epic and story | `W5` · [#664665](https://redmine.bjitgroup.com/issues/664665) → `W5-S1` · [#664673](https://redmine.bjitgroup.com/issues/664673), 24–29 December. |
| Frozen-release preflight and client presentation | [#660852](https://redmine.bjitgroup.com/issues/660852) → `W5-S1-T1`; [#660853](https://redmine.bjitgroup.com/issues/660853) → `W5-S1-T2`. Both show 24 December as the Redmine planning date. The live demo follows the assigned presentation slot. |
| AWS teardown | [#660854](https://redmine.bjitgroup.com/issues/660854) → `W5-S1-T3`. Planned **29 December**, estimate **2 h**. Requires the live handover and approved cleanup. |
| Final reflection | [#660855](https://redmine.bjitgroup.com/issues/660855) remains under W4-S5 as **`W4-S5-T5`**, estimate **1 h**. Its historical 24 December tracker date precedes the live cleanup it depends on. |
| Earlier parent links | [#659899](https://redmine.bjitgroup.com/issues/659899) is now under Week 1 [#659834](https://redmine.bjitgroup.com/issues/659834); [#659894](https://redmine.bjitgroup.com/issues/659894) is under W1-S3 [#659888](https://redmine.bjitgroup.com/issues/659888). |

| Week 4 due date | Task effort grouped by due date |
| --- | ---: |
| 21 Dec | 7.5 h |
| 22 Dec | 7 h |
| 23 Dec | 8 h |
| 24 Dec | 15.83 h |
| **Week 4 total** | **38.33 h** |

The 24 December Week 4 due-date total includes the 1 h reflection. Week 5 separately has 2.5 h placed on 24 December and 2 h on 29 December. This is a due-date load, so reconcile the final freeze and live handover slots before treating it as a daily work schedule.

## Week 1 · Establish the project baseline and demonstrate LearnHub locally

`W1` · [#659834](https://redmine.bjitgroup.com/issues/659834) · 1 Dec – 4 Dec · 26.8 h planned

- **Goal**
  - Confirm scope, project ownership, and kickoff deliverables
  - Present a working LMS and obtain approval for the delivery plan
- **Approach.** Set up the private repository and Redmine project, demonstrate the local application, prepare the four planning documents, and test the Databricks path once.
- **Done when**
  - The local demo, planning package, and one-time pipeline evidence are available before the checkpoint
  - Instructor approval or follow-up actions are recorded
- **Evidence**
  - Selection sheet entry and first commit
  - BRD, WBS, Project Plan, and Technical Specification v1
  - Local demo and Databricks evidence links

### W1-S1 · LearnHub is registered and the private project workspace is ready

[#659844](https://redmine.bjitgroup.com/issues/659844) · Parent `W1` · 1 Dec – 3 Dec · 3.8 h planned

- **Goal.** Establish project ownership and the application-only code baseline
- **Approach.** Register the application, create the private repository, grant the instructor access, and set up Redmine.
- **Done when.** Selection is recorded, the instructor can access the repository, and the baseline commit contains application code only
- **Evidence**
  - Selection sheet row
  - Repository access and first commit links
  - Private Redmine project link

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W1-S1-T1` · [#659873](https://redmine.bjitgroup.com/issues/659873) | Register LearnHub in the application selection sheet | 1 Dec | 1 Dec | 0.3 | — |
| `W1-S1-T2` · [#659878](https://redmine.bjitgroup.com/issues/659878) | Create the private GitHub repository and invite the instructor | 1 Dec | 1 Dec | 1 | — |
| `W1-S1-T3` · [#659882](https://redmine.bjitgroup.com/issues/659882) | Review repository and commit the application-code baseline | 1 Dec | 3 Dec | 1.5 | `W1-S1-T2` |
| `W1-S1-T4` · [#659883](https://redmine.bjitgroup.com/issues/659883) | Set up the private Redmine project for tracking and evidence | 1 Dec | 1 Dec | 1 | — |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W1-S1-T1 · Register LearnHub in the application selection sheet

- **Goal.** Make application selection traceable
- **Approach.** Record LearnHub as the proposed microservices application for the final project.
- **Done when.** The selection entry identifies LearnHub and its application category
- **Evidence.** Selection sheet row or confirmation

#### W1-S1-T2 · Create the private GitHub repository and invite the instructor

- **Goal.** Provide controlled access to the project source
- **Approach.** Set up the repository for LearnHub and add the instructor as a collaborator.
- **Done when**
  - Repository visibility is private
  - The instructor invitation has been sent or accepted
- **Evidence.** Repository settings or invitation evidence

#### W1-S1-T3 · Review repository and commit the application-code baseline

- **Goal**
  - Establish a reviewable code baseline
  - Exclude local secrets and non-application files
- **Approach.** Review the staged source and dependencies before committing the initial application baseline. Keep local container and platform files outside the initial code-only commit.
- **Done when**
  - The first commit contains application code only
  - The staged file list contains no secrets or platform code
- **Evidence.** Initial commit ID and staged file inventory

#### W1-S1-T4 · Set up the private Redmine project for tracking and evidence

- **Goal.** Prepare the place for the WBS hierarchy and checkpoint evidence
- **Approach.** Confirm access to the assigned project, trackers, and time entry fields for project work.
- **Done when.** The private project supports epics, stories, tasks, and evidence attachments
- **Evidence.** Redmine project link or setup screenshot

</details>

### W1-S2 · LearnHub runs locally and its core workflow is ready to demonstrate

[#659884](https://redmine.bjitgroup.com/issues/659884) · Parent `W1` · 2 Dec – 3 Dec · 5 h planned

- **Goal.** Demonstrate a functioning learning management system on the local machine
- **Approach.** Start the available local runtime, check its services, and walk through the real instructor and student workflow.
- **Done when.** A course can be published, enrolled in, completed, and confirmed with an in-app notification
- **Evidence**
  - Local startup and health output
  - Workflow screenshots or smoke output

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W1-S2-T1` · [#659885](https://redmine.bjitgroup.com/issues/659885) | Configure LearnHub locally and verify that each service starts | 2 Dec | 3 Dec | 3 | `W1-S1-T3` |
| `W1-S2-T2` · [#659887](https://redmine.bjitgroup.com/issues/659887) | Demonstrate the instructor-to-student workflow in the local application | 2 Dec | 3 Dec | 2 | `W1-S2-T1` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W1-S2-T1 · Configure LearnHub locally and verify that each service starts

- **Goal.** Make LearnHub accessible on the local machine
- **Approach.** Set the required local environment and start the four APIs, the frontend, and their dependencies using the available local runtime.
- **Done when**
  - The frontend opens locally
  - The service and data dependency checks succeed
- **Evidence.** Local startup output and health results

#### W1-S2-T2 · Demonstrate the instructor-to-student workflow in the local application

- **Goal.** Prove the core path uses the running services
- **Approach.** Publish a course with lessons as an instructor, then enroll and complete it as a student.
- **Done when**
  - The instructor can view student completion
  - The student reaches 100% and receives an in-app notification
- **Evidence.** Workflow screenshots or smoke test output

</details>

### W1-S3 · The instructor can review the project scope, schedule, and technical design

[#659888](https://redmine.bjitgroup.com/issues/659888) · Parent `W1` · 1 Dec – 4 Dec · 11.5 h planned

- **Goal.** Provide the four checkpoint documents and the Redmine work hierarchy
- **Approach.** Write the scope, WBS, project schedule, and technical specification using the assignment documents and the verified application baseline.
- **Done when.** The four documents and the four Redmine epics are available for review
- **Evidence**
  - BRD, WBS, Project Plan, and Technical Specification v1
  - Redmine hierarchy link

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W1-S3-T1` · [#659889](https://redmine.bjitgroup.com/issues/659889) | Draft the business requirements and checkpoint acceptance criteria | 2 Dec | 3 Dec | 2.5 | — |
| `W1-S3-T2` · [#659890](https://redmine.bjitgroup.com/issues/659890) | Build the four-epic WBS with dated stories and tasks | 2 Dec | 2 Dec | 2.5 | `W1-S3-T1` |
| `W1-S3-T3` · [#659892](https://redmine.bjitgroup.com/issues/659892) | Prepare the project schedule with milestones, risks, and dependencies | 1 Dec | 4 Dec | 2 | `W1-S3-T2` |
| `W1-S3-T4` · [#659893](https://redmine.bjitgroup.com/issues/659893) | Draft Technical Specification v1 for the LearnHub application and platform | 3 Dec | 3 Dec | 2.5 | `W1-S2-T1` |
| `W1-S3-T5` · [#659894](https://redmine.bjitgroup.com/issues/659894) | Enter the four-epic delivery hierarchy and estimates in Redmine | 4 Dec | 4 Dec | 2 | `W1-S1-T4`, `W1-S3-T2`, `W1-S3-T3`, `W1-S3-T4` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W1-S3-T1 · Draft the business requirements and checkpoint acceptance criteria

- **Goal.** Create a shared definition of project scope
- **Approach.** Write the BRD with the target audience, local application scope, environment requirements, and measurable checkpoint outcomes.
- **Done when**
  - All ten handbook must-haves map to observable outcomes
  - Application boundaries are stated
- **Evidence.** BRD link and review notes

#### W1-S3-T2 · Build the four-epic WBS with dated stories and tasks

- **Goal.** Make the full scope schedulable and traceable
- **Approach.** Break the instructor checkpoints into WBS rows with uppercase IDs, dates, estimates, and evidence.
- **Done when**
  - Four epics have unique IDs and all child rows have parents
  - Each task is at most eight hours and uses a working date
- **Evidence.** Completed Excel WBS and checkpoint mapping

#### W1-S3-T3 · Prepare the project schedule with milestones, risks, and dependencies

- **Goal.** Set realistic dates for all checkpoints and freezes
- **Approach.** Use the instructor calendar to set the delivery schedule, identify external dependencies, and assign mitigations and evidence dates.
- **Done when**
  - The schedule includes holidays, freezes, and handover
  - The key dependencies and risks have owners or responses
- **Evidence.** Project Plan and risk log

#### W1-S3-T4 · Draft Technical Specification v1 for the LearnHub application and platform

- **Goal.** Give reviewers a technical baseline to approve
- **Approach.** Document service interfaces, database boundaries, asynchronous delivery, and proposed DEV and PROD architecture.
- **Done when.** The specification identifies all services, their data ownership, and planned deployment choices
- **Evidence.** Technical Specification v1 and architecture diagram

#### W1-S3-T5 · Enter the four-epic delivery hierarchy and estimates in Redmine

- **Goal.** Give the instructor a traceable delivery board
- **Approach.** Create corresponding Redmine items, set parent links and dates, and retain a mapping from WBS IDs to ticket IDs.
- **Done when.** Four epics and their children have correct parents, dates, and estimates
- **Evidence.** Redmine work structure link and ID mapping

</details>

### W1-S4 · A sample enrollment export completes the required Databricks data path

[#659895](https://redmine.bjitgroup.com/issues/659895) · Parent `W1` · 4 Dec · 4.5 h planned

- **Goal.** Test the required cloud data handoff early with a small sample
- **Approach.** Use a private workspace and a minimal, approved S3 path for a single end-to-end test.
- **Done when.** A sample reaches S3, Unity Catalog, and a successful Databricks job
- **Evidence**
  - S3 object reference
  - Unity Catalog volume reference
  - Databricks job run ID

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W1-S4-T1` · [#659897](https://redmine.bjitgroup.com/issues/659897) | Create the Databricks Free Edition workspace and prepare a safe sample | 4 Dec | 4 Dec | 1 | `W1-S1-T1` |
| `W1-S4-T2` · [#659898](https://redmine.bjitgroup.com/issues/659898) | Run one sample export through S3, Unity Catalog, and Databricks | 4 Dec | 4 Dec | 3.5 | `W1-S4-T1` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W1-S4-T1 · Create the Databricks Free Edition workspace and prepare a safe sample

- **Goal.** Prepare inputs for the first-week feasibility test
- **Approach.** Set up the assigned individual workspace and prepare a small sample of enrollment events without personal details.
- **Done when.** The workspace is accessible and the sample contains no names or email addresses
- **Evidence.** Workspace access confirmation and sample schema

#### W1-S4-T2 · Run one sample export through S3, Unity Catalog, and Databricks

- **Goal.** Prove the export-to-job path before Checkpoint 1
- **Approach.** With assigned AWS access, prepare a minimal private S3 location from code, preserve the raw sample, push the same file to a Unity Catalog volume, and execute the test job.
- **Done when**
  - A date-partitioned S3 object and matching volume file exist
  - The Databricks job reads them successfully without exposing credentials
- **Evidence.** S3 object key, workspace volume path, and successful run ID

</details>

### W1-S5 · The instructor can review Checkpoint 1 and record a decision

[#659899](https://redmine.bjitgroup.com/issues/659899) · Parent `W1` · 4 Dec · 2 h planned

- **Goal.** Present the local demo and agree the delivery plan
- **Approach.** Post the evidence in Redmine before the meeting and capture the decision and any follow-up.
- **Done when.** The evidence page and instructor decision are recorded
- **Evidence**
  - Redmine checkpoint page
  - Review notes or approval

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W1-S5-T1` · [#659900](https://redmine.bjitgroup.com/issues/659900) | Post the Checkpoint 1 evidence page with the local demo and planning links | 4 Dec | 4 Dec | 1 | `W1-S2-T2`, `W1-S3-T5`, `W1-S4-T2` |
| `W1-S5-T2` · [#659902](https://redmine.bjitgroup.com/issues/659902) | Present the local application and record the instructor’s plan decision | 4 Dec | 4 Dec | 1 | `W1-S5-T1` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W1-S5-T1 · Post the Checkpoint 1 evidence page with the local demo and planning links

- **Goal.** Make every Checkpoint 1 deliverable easy to find
- **Approach.** Assemble the local startup proof, planning documents, Redmine hierarchy, and Databricks run evidence in the checkpoint page.
- **Done when.** The evidence page is submitted before the review and all links resolve
- **Evidence.** Redmine Checkpoint 1 URL

#### W1-S5-T2 · Present the local application and record the instructor’s plan decision

- **Goal.** Capture the decision and any follow-up work
- **Approach.** Demonstrate the live LearnHub workflow and request approval for the project approach and scope.
- **Done when.** The review result and any required changes are recorded
- **Evidence.** Instructor feedback or approval and follow-up ticket links

</details>

## Week 2 · Build reproducible K3s environments for local DEV and AWS PROD

`W2` · [#660711](https://redmine.bjitgroup.com/issues/660711) · 7 Dec – 11 Dec · 37.1 h planned

- **Goal**
  - Run the complete LearnHub stack in both environments
  - Capture evidence that DEV and PROD can be recreated from code
- **Approach.** Build application images and deploy Kubernetes manifests in a local VM and on the assigned single-node AWS host. Provision AWS through Terraform and record the instance, access, naming, and storage decisions.
- **Done when**
  - Both environments complete the same smoke workflow and all services are healthy
  - Code, deployment evidence, and AWS ownership checks are linked
- **Evidence**
  - DEV VM and K3s evidence
  - Terraform and AWS inventory
  - Matching release references and smoke results for DEV and PROD

### W2-S1 · The complete LearnHub stack runs on the local DEV K3s cluster

[#660769](https://redmine.bjitgroup.com/issues/660769) · Parent `W2` · 7 Dec – 10 Dec · 16.5 h planned

- **Goal.** Make container builds and the DEV environment repeatable
- **Approach.** Package each application service, build the local VM, and deploy the K3s manifests.
- **Done when.** The entire stack is healthy and the DEV environment can be recreated from code
- **Evidence**
  - Docker build evidence
  - DEV provisioning and redeployment logs

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W2-S1-T1` · [#660772](https://redmine.bjitgroup.com/issues/660772) | Build independently deployable images for all LearnHub application services | 7 Dec | 7 Dec | 3.5 | `W1-S5-T2` |
| `W2-S1-T2` · [#660773](https://redmine.bjitgroup.com/issues/660773) | Provision the local DEV virtual machine and install single-node K3s from code | 7 Dec | 7 Dec | 3.5 | `W1-S5-T2` |
| `W2-S1-T3` · [#660774](https://redmine.bjitgroup.com/issues/660774) | Define application workloads, internal services, and persistent storage for DEV and PROD | 8 Dec | 8 Dec | 4.5 | `W2-S1-T1`, `W2-S1-T2` |
| `W2-S1-T4` · [#660775](https://redmine.bjitgroup.com/issues/660775) | Deploy LearnHub to DEV and run the application smoke workflow | 8 Dec | 8 Dec | 3 | `W2-S1-T3` |
| `W2-S1-T5` · [#660776](https://redmine.bjitgroup.com/issues/660776) | Recreate DEV from source and record the environment setup steps | 10 Dec | 10 Dec | 2 | `W2-S1-T4` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W2-S1-T1 · Build independently deployable images for all LearnHub application services

- **Goal**
  - Make service builds reproducible
  - Check that each application image starts independently
- **Approach.** Prepare local Dockerfiles and build each of the four API images and the frontend using pinned dependencies and appropriate runtime images.
- **Done when**
  - All five images build successfully and expose their expected health or HTTP port
  - Runtime users and build inputs are documented
- **Evidence.** Image build logs and references

#### W2-S1-T2 · Provision the local DEV virtual machine and install single-node K3s from code

- **Goal.** Make DEV repeatable on the local machine
- **Approach.** Prepare version-controlled machine and bootstrap definitions for the local DEV host. Capture the K3s version and validate its initial state.
- **Done when.** The VM can be created from the definitions and the K3s node reports Ready
- **Evidence.** Local VM configuration, bootstrap log, and node status

#### W2-S1-T3 · Define application workloads, internal services, and persistent storage for DEV and PROD

- **Goal**
  - Package the complete stack for K3s
  - Set initial resource requests and service boundaries
- **Approach.** Create shared Kubernetes manifests with environment-specific settings for the frontend, APIs, PostgreSQL, MongoDB, and RabbitMQ. Provide the database bootstrap job, cluster DNS, health probes, and storage claims. Route DEV browser traffic through bundled Traefik to the frontend Service.
- **Done when**
  - Manifests validate and reference images and configuration for every service
  - Private dependencies use cluster networking and state uses persistent claims
- **Evidence.** Manifest validation output and configuration diff

#### W2-S1-T4 · Deploy LearnHub to DEV and run the application smoke workflow

- **Goal.** Prove the full stack runs inside DEV K3s
- **Approach.** Apply the manifests to the local VM, check workload readiness, and exercise publishing, enrollment, and notification delivery.
- **Done when**
  - All application services are ready
  - The instructor-to-student smoke workflow passes in DEV
- **Evidence.** Pod and PVC status plus smoke output

On 8 December 2026, the local WSL K3s DEV deployment used eight images imported
from Docker through the original Kustomize configuration. The current image
references are configured in the [Helm values](../infra/helm/learnhub/values-dev.yaml).
All eight workloads reported ready, the PostgreSQL bootstrap Job completed,
and all three PVCs were bound. The forwarded frontend and catalog returned HTTP
200, and `tests/smoke.py` passed the instructor-to-student workflow, including
enrollment, course completion, and notification delivery. The
[deployment guide](deployment.md) records the image import and verification steps.

Helm 4.3.1 lint and render checks passed for the DEV and PROD values. The local
DEV API accepted a server-side dry run of the chart and a dry run of the
in-place Helm adoption command. These checks used the [shared Helm chart](../infra/helm/learnhub/Chart.yaml).

The live DEV stack was adopted into Helm release `learnhub` at revision 2
using client-side apply. All eight workloads reached one ready replica, and
the three existing PVCs retained their original volume identities. The
frontend and catalog returned HTTP 200, and the instructor-to-student smoke
test passed through the port-forward, including enrollment, completion, and
notification delivery.

On 9 December 2026, the DEV K3s service was restarted with bundled Traefik and
ServiceLB enabled. Two consecutive executions of the [DEV deploy script](../infra/dev/deploy.sh)
advanced the release to revision 3 and verified the UI, frontend liveness, and
catalog through the node's HTTP endpoint. The Windows host received HTTP 200,
the instructor-to-student smoke test passed through Traefik, and the three PVCs
retained their identities and remained bound.

#### W2-S1-T5 · Recreate DEV from source and record the environment setup steps

- **Goal.** Prove environment reproducibility
- **Approach.** Recreate the DEV environment or an isolated equivalent from the documented definitions. Use the DEV deploy script and verify application readiness and access through Traefik.
- **Done when.** A clean deployment succeeds using repository code and documented inputs
- **Evidence.** Fresh DEV provisioning log and readiness evidence

</details>

### W2-S2 · The complete LearnHub stack runs on the assigned AWS PROD node

[#660770](https://redmine.bjitgroup.com/issues/660770) · Parent `W2` · 9 Dec – 11 Dec · 17.6 h planned

- **Goal.** Provision the AWS environment through Terraform and deploy LearnHub to K3s
- **Approach.** Create a tagged single-node platform, configure private registry access, then deploy and check the application.
- **Done when.** The learner workflow succeeds in PROD and required AWS ownership constraints are verified
- **Evidence**
  - Terraform and deployment evidence
  - PROD smoke result and AWS tag inventory

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W2-S2-T1` · [#660777](https://redmine.bjitgroup.com/issues/660777) | Provision the approved AWS network, registry, and K3s instance with Terraform | 9 Dec | 10 Dec | 4 | `W1-S5-T2` |
| `W2-S2-T2` · [#660778](https://redmine.bjitgroup.com/issues/660778) | Bootstrap K3s on the AWS node and publish approved application images | 9 Dec | 10 Dec | 3.5 | `W2-S2-T1`, `W2-S1-T1` |
| `W2-S2-T3` · [#660779](https://redmine.bjitgroup.com/issues/660779) | Deploy LearnHub to AWS PROD with private stateful services | 10 Dec | 11 Dec | 3.5 | `W2-S2-T2`, `W2-S1-T4` |
| `W2-S2-T4` · [#660780](https://redmine.bjitgroup.com/issues/660780) | Automate the AWS workday start and shutdown schedule and verify recovery | 10 Dec | 10 Dec | 2 | `W2-S2-T3` |
| `W2-S2-T5` · [#660781](https://redmine.bjitgroup.com/issues/660781) | Run the PROD smoke workflow and check single-node resource headroom | 11 Dec | 11 Dec | 2 | `W2-S2-T3` |
| `W2-S2-T6` · [#660782](https://redmine.bjitgroup.com/issues/660782) | Audit AWS tags and record the second Week 2 cost check | 11 Dec | 11 Dec | 1 | `W2-S2-T7` |
| `W2-S2-T7` · [#660783](https://redmine.bjitgroup.com/issues/660783) | Capture the first AWS cost and ownership baseline for PROD | 9 Dec | 10 Dec | 0.3 | `W2-S2-T1` |
| `W2-S2-T8` · [#660784](https://redmine.bjitgroup.com/issues/660784) | Verify the PROD Terraform plan and document the rebuild sequence | 11 Dec | 11 Dec | 1.3 | `W2-S2-T5` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W2-S2-T1 · Provision the approved AWS network, registry, and K3s instance with Terraform

- **Goal.** Create the PROD footprint from code
- **Approach.** Use Singapore, tagged resources, one t3a.medium, and up to 30 GB of gp3. Configure the assigned network range, required names, IAM boundaries, and remote state within the approved AWS services. [Terraform provisioning guide](../infra/terraform/run-instruction.md)
- **Done when**
  - Terraform creates only approved resources with required names and tags
  - Access uses scoped roles and the approved administration path
- **Evidence**
  - Terraform plan and apply output
  - AWS inventory and tag export
- **Verified 10 Dec 2026.** Terraform added 21 resources in Singapore with no replacements or deletions. EC2 instance `i-02b3ca3bbbed3fc27` was running, passed both AWS health checks, and reported `Online` in Systems Manager. Outbound TCP 80 and 443 each carried all five required tags, and all six workday schedules were enabled. A follow-up Terraform plan reported no changes.

#### W2-S2-T2 · Bootstrap K3s on the AWS node and publish approved application images

- **Goal.** Prepare PROD to deploy a verified build
- **Approach.** Configure K3s and private registry access on the assigned instance. Publish the application images and keep immutable digests for deployment evidence.
- **Done when.** The AWS node reports Ready and can pull the required application images from ECR
- **Evidence.** K3s bootstrap output plus ECR image digests
- **Bootstrap verified 10 Dec 2026.** The K3s node reached `Ready`, Traefik completed its rollout, and the bootstrap created the `learnhub-prod` namespace and `learnhub-local-retain` StorageClass.

#### W2-S2-T3 · Deploy LearnHub to AWS PROD with private stateful services

- **Goal.** Run the full stack on the permitted AWS node
- **Approach.** Apply the production manifests, bootstrap the databases, wire service-specific configuration and secret references, and enable the approved frontend routing path.
- **Done when**
  - Workloads are healthy and the frontend is reachable through the approved route
  - Data dependencies remain internal and persistent
- **Evidence**
  - PROD pod, service, and PVC output
  - Frontend access evidence

#### W2-S2-T4 · Automate the AWS workday start and shutdown schedule and verify recovery

- **Goal.** Control compute spend and restore availability automatically
- **Approach.** Configure the instance schedule from code in the project time zone. Test a controlled stop and start and observe service readiness and data retention.
- **Done when**
  - The instance stops and restarts on the intended schedule
  - LearnHub returns healthy with its data after restart
- **Evidence.** Schedule configuration, restart event, and post-start checks

#### W2-S2-T5 · Run the PROD smoke workflow and check single-node resource headroom

- **Goal.** Verify usable PROD and capture a sizing baseline
- **Approach.** Exercise the same application workflow as DEV while checking CPU, memory, disk, and container restarts on the single node.
- **Done when**
  - The smoke workflow passes
  - The report records measured resource usage and any constraints
- **Evidence.** PROD smoke run plus resource and container metrics

#### W2-S2-T6 · Audit AWS tags and record the second Week 2 cost check

- **Goal.** Check ownership and keep AWS costs visible
- **Approach.** Compare the resource inventory and current usage against the assigned region, tags, and instance policy. Reconcile the second review with the first cost baseline.
- **Done when**
  - All owned resources have the required tags
  - Two dated cost checks and any data lag are recorded
- **Evidence.** Tag inventory and dated Cost Explorer output

#### W2-S2-T7 · Capture the first AWS cost and ownership baseline for PROD

- **Goal.** Establish the baseline for later cost checks
- **Approach.** Record available Cost Explorer data and the project-tagged resource inventory at the time of initial provisioning.
- **Done when.** The first cost review records dated results or the expected billing delay
- **Evidence.** Cost Explorer output and resource inventory

#### W2-S2-T8 · Verify the PROD Terraform plan and document the rebuild sequence

- **Goal.** Make the production rebuild repeatable
- **Approach.** Compare the deployed resources with Terraform state and record the code-driven bootstrap and application deployment sequence needed to reproduce PROD.
- **Done when**
  - The second Terraform plan records any drift
  - The rebuild notes link the infrastructure and deployment definitions
- **Evidence.** Terraform plan and PROD rebuild notes

</details>

### W2-S3 · Checkpoint 2 can verify both environments and their rebuild instructions

[#660771](https://redmine.bjitgroup.com/issues/660771) · Parent `W2` · 11 Dec · 3 h planned

- **Goal.** Show environment parity and provide evidence before the review
- **Approach.** Compare application releases, validate access, attach the AWS inventory, and demonstrate both environments.
- **Done when.** Checkpoint 2 covers requirements 1–3 with links to DEV and PROD proof
- **Evidence**
  - Redmine checkpoint page
  - Side-by-side smoke results and release references

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W2-S3-T1` · [#660785](https://redmine.bjitgroup.com/issues/660785) | Post Checkpoint 2 evidence for DEV, PROD, and infrastructure rebuilds | 11 Dec | 11 Dec | 2 | `W2-S1-T5`, `W2-S2-T5`, `W2-S2-T6`, `W2-S2-T8` |
| `W2-S3-T2` · [#660786](https://redmine.bjitgroup.com/issues/660786) | Demonstrate both deployed K3s environments at Checkpoint 2 | 11 Dec | 11 Dec | 1 | `W2-S3-T1` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W2-S3-T1 · Post Checkpoint 2 evidence for DEV, PROD, and infrastructure rebuilds

- **Goal.** Make requirements 1–3 reviewable
- **Approach.** Link both smoke tests, the local VM recreation, Terraform output, workload inventory, and AWS naming and tagging evidence in Redmine.
- **Done when.** The evidence page is available before the review and maps each requirement to working proof
- **Evidence.** Redmine Checkpoint 2 page and evidence links

#### W2-S3-T2 · Demonstrate both deployed K3s environments at Checkpoint 2

- **Goal.** Confirm the platform milestone
- **Approach.** Walk through DEV and PROD, show the application and service state, and log the instructor’s decision.
- **Done when.** Both environments are demonstrated and feedback is recorded
- **Evidence.** Checkpoint review notes and follow-up links

</details>

## Week 3 · Demonstrate safe production releases and service observability

`W3` · [#660767](https://redmine.bjitgroup.com/issues/660767) · 14 Dec – 18 Dec · 33 h planned

- **Goal**
  - Promote a tested, scanned image from DEV to PROD with approval
  - Prove rollback, per-service visibility, and a measured service level
- **Approach.** Automate service-specific builds and promotion by digest. Add a lightweight monitoring and alerting path that fits the single-node platform.
- **Done when**
  - A one-service release reaches PROD through the approval gate
  - A bad stateless release rolls back under traffic without an observed outage
  - Health, a delivered alert, and service-level measurements are shown
- **Evidence**
  - Pipeline and approval links
  - Digest and rollback probe output
  - Dashboard, alert, and service-level evidence

### W3-S1 · A tested service release reaches PROD and can be safely rolled back

[#660787](https://redmine.bjitgroup.com/issues/660787) · Parent `W3` · 14 Dec – 17 Dec · 13.5 h planned

- **Goal.** Automate a one-service release and roll it back under traffic
- **Approach.** Use service-scoped pipeline jobs with tests and security checks, promote by digest, and validate rollback with continuous requests.
- **Done when.** The same digest reaches DEV and PROD and healthy responses continue during the tested stateless rollback
- **Evidence**
  - Pipeline, scan and approval links
  - Digest comparison and rollback probe output

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W3-S1-T1` · [#660796](https://redmine.bjitgroup.com/issues/660796) | Configure service-scoped CI with targeted tests and container builds | 14 Dec | 14 Dec | 3.5 | `W2-S3-T2` |
| `W3-S1-T2` · [#660797](https://redmine.bjitgroup.com/issues/660797) | Scan candidate images and publish approved digests with build evidence | 14 Dec | 14 Dec | 2.5 | `W3-S1-T1` |
| `W3-S1-T3` · [#660798](https://redmine.bjitgroup.com/issues/660798) | Promote the tested DEV image digest through an approval-controlled PROD release | 15 Dec | 15 Dec | 4 | `W3-S1-T2` |
| `W3-S1-T4` · [#660799](https://redmine.bjitgroup.com/issues/660799) | Exercise a bad stateless release and roll back while probing availability | 17 Dec | 17 Dec | 3.5 | `W3-S1-T3` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W3-S1-T1 · Configure service-scoped CI with targeted tests and container builds

- **Goal.** Make single-service changes independently releasable
- **Approach.** Trigger only the affected service builds when service paths change and account for shared code changes. Run the appropriate tests before publishing any artifact.
- **Done when.** An application change runs only its intended jobs and a failing test stops the build from progressing
- **Evidence.** Pipeline configuration and green and blocked run links

#### W3-S1-T2 · Scan candidate images and publish approved digests with build evidence

- **Goal.** Make security checks and image identity traceable
- **Approach.** Scan the built artifact, apply the agreed policy gate, and publish permitted signed-off artifacts to ECR with their digests and supply-chain evidence.
- **Done when**
  - A policy failure prevents promotion
  - A passing artifact has a recorded digest and scan result
- **Evidence.** CI scan output, image digest, and build provenance

#### W3-S1-T3 · Promote the tested DEV image digest through an approval-controlled PROD release

- **Goal**
  - Automate releases with a review gate
  - Preserve the tested artifact across environments
- **Approach.** Update the version-controlled deployment references, run DEV smoke checks, and require approval before the release workflow promotes the exact digest to PROD.
- **Done when**
  - DEV and PROD report the same digest
  - Approval is recorded and deployment runs without manual edits
- **Evidence.** Pipeline deployment evidence, approval entry, and digest comparison

#### W3-S1-T4 · Exercise a bad stateless release and roll back while probing availability

- **Goal.** Demonstrate rollback under traffic without an observed outage
- **Approach.** Use a controlled stateless release failure, preserve the ready revision, and restore the previous digest with the documented rollback path. Keep a continuous HTTP probe running throughout.
- **Done when**
  - The previous digest is restored
  - Probe results show zero failed requests during the measured test interval
- **Evidence.** Rollback event, deployment history, and timestamped probe output

</details>

### W3-S2 · An operator can see service health and receive an actionable alert

[#660788](https://redmine.bjitgroup.com/issues/660788) · Parent `W3` · 14 Dec – 18 Dec · 8.5 h planned

- **Goal.** Make service health and one measured service level visible
- **Approach.** Collect health and structured signals, define a service-level target, and trigger a controlled alarm.
- **Done when.** A dashboard shows every service, an alert is received, and an SLI result is recorded
- **Evidence**
  - Dashboard and delivered alert
  - SLI definition and measurement

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W3-S2-T1` · [#660800](https://redmine.bjitgroup.com/issues/660800) | Define the service-level target and the signals for every LearnHub service | 14 Dec | 17 Dec | 2 | `W2-S2-T5` |
| `W3-S2-T2` · [#660805](https://redmine.bjitgroup.com/issues/660805) | Publish health checks, structured logs, and an operator dashboard | 15 Dec | 15 Dec | 3 | `W3-S2-T1` |
| `W3-S2-T3` · [#660806](https://redmine.bjitgroup.com/issues/660806) | Trigger a controlled service failure and verify alert delivery and recovery | 17 Dec | 17 Dec | 2 | `W3-S2-T2` |
| `W3-S2-T4` · [#660808](https://redmine.bjitgroup.com/issues/660808) | Measure the agreed service-level indicator and record the result | 18 Dec | 18 Dec | 1.5 | `W3-S2-T2`, `W3-S2-T3` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W3-S2-T1 · Define the service-level target and the signals for every LearnHub service

- **Goal.** Make health coverage and client expectations measurable
- **Approach.** Agree a probe, measurement window, and target for critical learner availability. List health and alert signals for the frontend, four APIs, and backing services.
- **Done when.** The SLI, target, measurement window, and monitored components are documented
- **Evidence.** SLI and service coverage specification

#### W3-S2-T2 · Publish health checks, structured logs, and an operator dashboard

- **Goal.** Give operators one view of application health
- **Approach.** Collect readiness and dependency signals, organize them in a dashboard, and apply the required seven-day log retention policy.
- **Done when.** The dashboard displays each service with timestamped health and logs are subject to the agreed retention
- **Evidence.** Dashboard capture and log retention configuration

#### W3-S2-T3 · Trigger a controlled service failure and verify alert delivery and recovery

- **Goal.** Prove the alert reaches its intended recipient
- **Approach.** Induce an isolated failure, check delivery through the configured alerts, and restore the component after capturing timestamps.
- **Done when**
  - The alert contains the affected service and failure time
  - The dashboard shows recovery after remediation
- **Evidence.** Alert message, event timestamps, and recovery screenshot

#### W3-S2-T4 · Measure the agreed service-level indicator and record the result

- **Goal.** Report performance against the agreed target
- **Approach.** Use the agreed window to calculate the service-level result and state the observed interval and any gaps.
- **Done when.** The measured SLI is reported with its target, source, and sample window
- **Evidence.** Dashboard measurement and calculation output

</details>

### W3-S3 · Checkpoint 3 can verify the release path and operational signals

[#660789](https://redmine.bjitgroup.com/issues/660789) · Parent `W3` · 15 Dec – 18 Dec · 4 h planned

- **Goal.** Show the automated release, rollback, and health evidence to the client
- **Approach.** Link the evidence ahead of the review and demonstrate the release and monitoring scenarios.
- **Done when.** Requirements 4 and 5 are demonstrated and feedback is recorded
- **Evidence.** Redmine checkpoint page and review notes

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W3-S3-T1` · [#660814](https://redmine.bjitgroup.com/issues/660814) | Confirm pre-holiday AWS shutdown and record the midweek cost check | 15 Dec | 15 Dec | 1 | `W2-S2-T4` |
| `W3-S3-T2` · [#660816](https://redmine.bjitgroup.com/issues/660816) | Post Checkpoint 3 release, rollback, service-level, and alert evidence | 18 Dec | 18 Dec | 1.5 | `W3-S1-T4`, `W3-S2-T4` |
| `W3-S3-T3` · [#660818](https://redmine.bjitgroup.com/issues/660818) | Demonstrate a safe production change and an operational alert at Checkpoint 3 | 18 Dec | 18 Dec | 1.5 | `W3-S3-T2` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W3-S3-T1 · Confirm pre-holiday AWS shutdown and record the midweek cost check

- **Goal.** Honor the holiday shutdown and track spend
- **Approach.** Confirm the scheduled stop before Victory Day and check current usage in Cost Explorer while recording any reporting lag.
- **Done when**
  - The Dec 15 stop is covered by the schedule
  - A dated cost check is recorded
- **Evidence.** Schedule and stop event plus Cost Explorer output

#### W3-S3-T2 · Post Checkpoint 3 release, rollback, service-level, and alert evidence

- **Goal.** Make requirements 4–5 reviewable before the meeting
- **Approach.** Link the promotion approval, digest comparison, rollback probe, service dashboard, delivered alert, and SLI to the Redmine checkpoint page.
- **Done when.** The evidence page covers all requested checks before the review
- **Evidence.** Redmine Checkpoint 3 evidence page

#### W3-S3-T3 · Demonstrate a safe production change and an operational alert at Checkpoint 3

- **Goal.** Confirm the release and observability milestone
- **Approach.** Show the pipeline and health evidence in the approved production environment. Record the instructor’s feedback and any required fixes.
- **Done when.** The client can inspect automatic promotion, rollback, health, and alerting evidence
- **Evidence.** Checkpoint review notes and linked follow-ups

</details>

### W3-S4 · The daily enrollment data path is prepared for the reporting checkpoint

[#660790](https://redmine.bjitgroup.com/issues/660790) · Parent `W3` · 17 Dec – 18 Dec · 7 h planned

- **Goal.** Start collecting repeatable job history ahead of Checkpoint 4
- **Approach.** Schedule a minimal incremental export within working hours and prepare the job definitions in source control.
- **Done when.** Daily raw exports can reach the Databricks workspace on schedule
- **Evidence.** Scheduler configuration and initial job run history

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W3-S4-T1` · [#660827](https://redmine.bjitgroup.com/issues/660827) | Schedule incremental enrollment exports to private S3 and Unity Catalog | 17 Dec | 17 Dec | 3.5 | `W1-S4-T2`, `W2-S2-T3` |
| `W3-S4-T2` · [#660829](https://redmine.bjitgroup.com/issues/660829) | Define Databricks tables and a scheduled load from the staged enrollment data | 18 Dec | 18 Dec | 3 | `W3-S4-T1` |
| `W3-S4-T3` · [#660831](https://redmine.bjitgroup.com/issues/660831) | Record the second Week 3 AWS cost check before the weekend stop | 18 Dec | 18 Dec | 0.5 | `W3-S3-T1` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W3-S4-T1 · Schedule incremental enrollment exports to private S3 and Unity Catalog

- **Goal.** Capture repeatable raw data during working hours
- **Approach.** Implement a date-based export, preserve unmodified raw records in S3, then send the same file to the Databricks volume. Schedule the job before server shutdown with scoped access and a Parameter Store token reference.
- **Done when**
  - The export is incremental and a run produces matching raw and volume files
  - The export role and token are scoped
- **Evidence.** Schedule configuration, matched file proof, and role or parameter references

#### W3-S4-T2 · Define Databricks tables and a scheduled load from the staged enrollment data

- **Goal.** Prepare automated processing and early run history
- **Approach.** Version the job definition, bronze, silver, and gold table contracts, date parameter, and rollout sequence. Set the load to run after upload within Free Edition capacity.
- **Done when**
  - Job and table definitions are in code
  - The schedule follows the upload and an initial load is recorded
- **Evidence.** Job definition, schedule, and run history

#### W3-S4-T3 · Record the second Week 3 AWS cost check before the weekend stop

- **Goal.** Keep cost changes visible during delivery
- **Approach.** Record current spend, the comparison with the first check, and any unexpected usage while confirming the weekend shutdown.
- **Done when.** The second dated cost check and weekend stop are recorded
- **Evidence.** Cost Explorer evidence and stop schedule or event

</details>

### Week 3 evidence and follow-up

| Work package | Recorded evidence or status | Next verification |
| --- | --- | --- |
| **W3-S1** · Release and recovery | [Held release and owner decision](https://github.com/mirakib/skillforge-lms/actions/runs/49979847606), [DEV and PROD digest comparison](https://github.com/mirakib/skillforge-lms/actions/runs/49560838609), and 1,331 successful DEV rollback probes in [#660799](https://redmine.bjitgroup.com/issues/660799). | Retain the comparison, release and approval records with the handover. |
| **W3-S2** · Observability | [Dashboard and rules published](https://github.com/mirakib/skillforge-lms/actions/runs/50233877787). The frontend fault and recovery drill is tracked in [#660806](https://redmine.bjitgroup.com/issues/660806). | Confirm the notification record and effective log retention. Record the full-window PROD SLI in [#660808](https://redmine.bjitgroup.com/issues/660808). |
| **W3-S3** · Checkpoint review | [Checkpoint 3 Evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_3_Evidence) was published and linked from resolved [#660818](https://redmine.bjitgroup.com/issues/660818). | Keep review decisions and resulting actions linked to the demo task. |
| **W3-S4** · Reporting and cost | The one-time staged upload is recorded in [#659898](https://redmine.bjitgroup.com/issues/659898). The 18 December AWS cost record supports [#660831](https://redmine.bjitgroup.com/issues/660831). | Implement and verify the scheduled incremental export in #660827, then record the scheduled Databricks load in #660829. |
| **W4-S1 preparation** · Backup | The 17 December host cron evidence and manual uploads support [#660834](https://redmine.bjitgroup.com/issues/660834). | Restore both data stores in isolation and capture recovery measurements. |

The [Technical Specification v2](04-technical-specification.md) links the decisions, operational guides, and verification records behind this update.

## Week 4 · Prove operational readiness and complete the client handover

`W4` · [#660768](https://redmine.bjitgroup.com/issues/660768) · 21 Dec – 24 Dec · 38.33 h planned

- **Goal**
  - Show recoverability, security, reporting, and cost control
  - Freeze and present the release, then remove project AWS resources
- **Approach.** Finish recovery and data drills, publish operational documents, and complete the dated freeze and handover activities.
- **Done when**
  - Checkpoint 4 evidence covers requirements 6–10
  - Final tag, release declaration, and slides are submitted on schedule
  - Teardown proof, reflection, and time entries are complete
- **Evidence**
  - Restore and failure drills
  - Reports and operational documents
  - Redmine submissions and AWS teardown evidence

### W4-S1 · LearnHub data can be restored and recovery results are measured

[#660791](https://redmine.bjitgroup.com/issues/660791) · Parent `W4` · 21 Dec – 23 Dec · 9.5 h planned

- **Goal.** Protect state and demonstrate recovery from failure
- **Approach.** Back up application stores, perform tested restores, and rehearse a controlled failure with timestamped measurements.
- **Done when.** Recovery time and observed data loss are recorded against defined targets
- **Evidence**
  - Backup artifacts
  - Restore and recovery drill results

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W4-S1-T1` · [#660834](https://redmine.bjitgroup.com/issues/660834) | Configure scheduled backups for application data and cluster recovery inputs | 21 Dec | 21 Dec | 3.5 | `W2-S2-T3` |
| `W4-S1-T2` · [#660835](https://redmine.bjitgroup.com/issues/660835) | Restore PostgreSQL and MongoDB and measure recovery time and data loss | 22 Dec | 22 Dec | 3.5 | `W4-S1-T1` |
| `W4-S1-T3` · [#660836](https://redmine.bjitgroup.com/issues/660836) | Rehearse a controlled broker or node failure and capture service recovery | 23 Dec | 23 Dec | 2.5 | `W4-S1-T2`, `W3-S2-T3` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W4-S1-T1 · Configure scheduled backups for application data and cluster recovery inputs

- **Goal.** Protect the state required to restore LearnHub
- **Approach.** Back up PostgreSQL and MongoDB to approved private storage. Document the RabbitMQ configuration and durable message recovery boundary, persistent volumes, and K3s recovery inputs.
- **Done when**
  - A completed backup exists for both data stores
  - Broker and K3s recovery inputs and limits are documented
- **Evidence.** Backup schedule, protected artifact metadata, and recovery inputs inventory

#### W4-S1-T2 · Restore PostgreSQL and MongoDB and measure recovery time and data loss

- **Goal**
  - Prove backups are usable
  - Measure observed recovery time and data loss
- **Approach.** Restore from backup in an isolated environment, verify schema and representative records, and compare the timestamps and counts with the expected point of recovery.
- **Done when**
  - Both restores pass application-level checks
  - Recovery time and data loss are recorded against agreed targets
- **Evidence.** Restore logs, validation queries, and timestamped RTO/RPO evidence

#### W4-S1-T3 · Rehearse a controlled broker or node failure and capture service recovery

- **Goal.** Show application recovery under an operational failure
- **Approach.** Exercise an agreed failure scenario, observe the outage and queued work, recover the component, and verify LearnHub returns healthy and processes pending activity.
- **Done when**
  - The failure and recovery are visible with timestamps
  - Valid enrollment state and delayed event delivery are checked after recovery
- **Evidence.** Failure timeline, health events, and application validation output

</details>

### W4-S2 · The client can open a daily enrollment and course completion report

[#660792](https://redmine.bjitgroup.com/issues/660792) · Parent `W4` · 21 Dec – 23 Dec · 8.5 h planned

- **Goal.** Publish a validated daily report with repeatable processing
- **Approach.** Build and schedule the Databricks layers, validate data, and demonstrate email failure alerts and replay from raw.
- **Done when.** The dashboard shows validated results, the same day can safely be rerun, and a failed run alerts the owner
- **Evidence**
  - Job history and dashboard
  - Quality checks, alert email, and replay evidence

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W4-S2-T1` · [#660837](https://redmine.bjitgroup.com/issues/660837) | Implement daily enrollment and completion totals with privacy controls | 21 Dec | 21 Dec | 3 | `W3-S4-T2` |
| `W4-S2-T2` · [#660838](https://redmine.bjitgroup.com/issues/660838) | Publish the daily dashboard and verify the data-quality failure email | 22 Dec | 22 Dec | 2.5 | `W4-S2-T1` |
| `W4-S2-T3` · [#660839](https://redmine.bjitgroup.com/issues/660839) | Prove repeatable runs, date backfills, and a rebuild from retained raw data | 23 Dec | 23 Dec | 3 | `W4-S2-T2` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W4-S2-T1 · Implement daily enrollment and completion totals with privacy controls

- **Goal.** Build a trusted daily LMS dataset from the raw export
- **Approach.** Define the bronze, silver, and gold job stages for enrollments and completions. Apply types and business-key deduplication, then omit personal details from the reporting layers.
- **Done when**
  - Gold totals reconcile with valid source rows
  - Silver and gold exclude personal details and run under scoped access
- **Evidence.** Versioned job definitions, table checks, and reconciliation output

#### W4-S2-T2 · Publish the daily dashboard and verify the data-quality failure email

- **Goal.** Show validated daily results and make invalid loads visible
- **Approach.** Build the dashboard from gold and add checks for expected input volumes, key uniqueness, required fields, values, and source totals. Induce a failed check and confirm alert delivery.
- **Done when**
  - The dashboard reflects the last validated run
  - An invalid run fails, preserves the published report, and sends a dated failure email
- **Evidence.** Dashboard capture, failed job run, and delivered alert email

#### W4-S2-T3 · Prove repeatable runs, date backfills, and a rebuild from retained raw data

- **Goal.** Verify safe replay and recovery for the business report
- **Approach.** Rerun a date twice with the same expected output, backfill a previous date, then rebuild disposable silver and gold outputs from retained raw files.
- **Done when**
  - Repeat runs keep the same totals and no duplicate business keys
  - Backfill and rebuild results agree with expected source totals
- **Evidence.** Job run links, before and after totals, and raw object inventory

</details>

### W4-S3 · LearnHub access and AWS spending are checked against the project rules

[#660793](https://redmine.bjitgroup.com/issues/660793) · Parent `W4` · 21 Dec – 24 Dec · 3.5 h planned

- **Goal.** Verify least privilege, exposure, secret handling, and actual cost
- **Approach.** Inspect role permissions, network access and secret references, then compare actual spend with a monthly projection.
- **Done when.** Checks and remediation outcomes are documented, and cost calculations have a traceable basis
- **Evidence**
  - Access and network audit
  - Cost Explorer evidence and cost report

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W4-S3-T1` · [#660840](https://redmine.bjitgroup.com/issues/660840) | Record the first Week 4 AWS cost check and investigate unusual spend | 21 Dec | 21 Dec | 1 | `W2-S2-T6`, `W3-S4-T3` |
| `W4-S3-T2` · [#660841](https://redmine.bjitgroup.com/issues/660841) | Audit secret handling, network exposure, and least-privilege access | 22 Dec | 22 Dec | 1 | `W2-S2-T3`, `W3-S4-T1` |
| `W4-S3-T3` · [#660842](https://redmine.bjitgroup.com/issues/660842) | Record the second cost check and publish the AWS Cost Report | 24 Dec | 24 Dec | 1.5 | `W4-S3-T1`, `W4-S3-T2` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W4-S3-T1 · Record the first Week 4 AWS cost check and investigate unusual spend

- **Goal.** Track cost trends during the final week
- **Approach.** Review charges and look for unexpected resources, data transfer, or recurring storage costs. Compare the result with the earlier baseline.
- **Done when.** The first dated check lists observed charges and follow-up actions
- **Evidence.** Cost Explorer export and issue notes

#### W4-S3-T2 · Audit secret handling, network exposure, and least-privilege access

- **Goal.** Verify handbook security controls
- **Approach.** Inspect workload identities, secret references, private data services, allowed ingress, IAM boundaries, repository history checks, and the raw data export role. Record fixes or remaining findings.
- **Done when**
  - No sensitive material appears in code or images
  - Only approved access paths and scoped service permissions are enabled
- **Evidence.** Secret scan result, access matrix, and security-group or network-policy evidence

#### W4-S3-T3 · Record the second cost check and publish the AWS Cost Report

- **Goal.** Show cost is measured and actively controlled
- **Approach.** Summarize actual and projected monthly spending, major cost drivers, stop schedule, retention assumptions, and any billing data lag.
- **Done when.** The Cost Report explains actual and forecast spending and includes two dated checks
- **Evidence.** Cost Report, calculations, and dated Cost Explorer evidence

</details>

### W4-S4 · The instructor can review the operational documentation and Checkpoint 4 evidence

[#660794](https://redmine.bjitgroup.com/issues/660794) · Parent `W4` · 23 Dec – 24 Dec · 8.33 h planned

- **Goal.** Complete the required operating and handover package
- **Approach.** Prepare the runbook, recovery documents, cost report, and final technical specification with decision records.
- **Done when.** The required documents and must-have evidence are linked before Checkpoint 4
- **Evidence**
  - Document links
  - Checkpoint 4 page and feedback

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W4-S4-T1` · [#660843](https://redmine.bjitgroup.com/issues/660843) | Write the Operations Runbook for deployments, alerts, and data job support | 23 Dec | 23 Dec | 2.5 | `W4-S1-T1`, `W4-S2-T2` |
| `W4-S4-T2` · [#660844](https://redmine.bjitgroup.com/issues/660844) | Publish the Recovery Plan and Test Report with observed RTO and RPO | 24 Dec | 24 Dec | 1.5 | `W4-S1-T2`, `W4-S1-T3` |
| `W4-S4-T3` · [#660845](https://redmine.bjitgroup.com/issues/660845) | Finalize the Technical Specification and consolidate architectural Decision Records | 24 Dec | 24 Dec | 1.83 | `W4-S3-T2`, `W4-S4-T1` |
| `W4-S4-T4` · [#660846](https://redmine.bjitgroup.com/issues/660846) | Post Checkpoint 4 evidence for recovery, security, data, cost, and operations | 24 Dec | 24 Dec | 1.5 | `W4-S1-T3`, `W4-S2-T3`, `W4-S3-T3`, `W4-S4-T2`, `W4-S4-T3` |
| `W4-S4-T5` · [#660847](https://redmine.bjitgroup.com/issues/660847) | Demonstrate operational readiness and confirm the Christmas shutdown | 24 Dec | 24 Dec | 1 | `W4-S4-T4` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W4-S4-T1 · Write the Operations Runbook for deployments, alerts, and data job support

- **Goal.** Give another operator enough information to run the system
- **Approach.** Document deployment and rollback, health and alert triage, daily schedule, and how to rerun, backfill, and troubleshoot a failed data job.
- **Done when.** A reviewer can find the operating steps, commands, owners, and escalation path
- **Evidence.** Operations Runbook and review checklist

#### W4-S4-T2 · Publish the Recovery Plan and Test Report with observed RTO and RPO

- **Goal.** Make the recovery procedures and results traceable
- **Approach.** Document the backup scope, restore sequence, drill outcomes, and measured recovery time and data loss. Include recovery limitations and follow-up actions.
- **Done when.** The documents link backup and drill evidence and distinguish target from measured recovery outcomes
- **Evidence.** Recovery Plan, Test Report, and evidence links

#### W4-S4-T3 · Finalize the Technical Specification and consolidate architectural Decision Records

- **Goal.** Hand over an accurate as-built technical record
- **Approach.** Update application, infrastructure, pipeline, monitoring, and data diagrams and decisions to reflect the deployed platform.
- **Done when.** The final specification and decision records describe the implemented design and its trade-offs
- **Evidence.** Final Technical Specification and Decision Records list

#### W4-S4-T4 · Post Checkpoint 4 evidence for recovery, security, data, cost, and operations

- **Goal.** Give the instructor a direct path to each handover requirement
- **Approach.** Assemble the evidence for must-haves 6–10 and include the complete document package and scheduled job history in Redmine.
- **Done when.** All five requirements map to specific working evidence and the page is posted before the review
- **Evidence.** Redmine Checkpoint 4 page and coverage links

#### W4-S4-T5 · Demonstrate operational readiness and confirm the Christmas shutdown

- **Goal.** Close the readiness review and honor the holiday shutdown
- **Approach.** Show the restore, reporting, security, and documentation evidence at the checkpoint. Record feedback and confirm the instance is stopped before Dec 25.
- **Done when.** Checkpoint feedback is recorded and the scheduled Dec 24 shutdown is verified
- **Evidence.** Review notes and instance stop event or schedule evidence

</details>

### W4-S5 · The final release is frozen, presented, and cleaned up

[#660795](https://redmine.bjitgroup.com/issues/660795) · Parent `W4` · 24 Dec · 8.5 h planned

- **Goal.** Prepare the frozen release and submit the handover material. Record the reflection once delivery and cleanup evidence is available.
- **Evidence.** Reviewed release candidate, rehearsal checklist, final release declaration and slides, reflection and reconciled time logs.

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W4-S5-T1` · [#660848](https://redmine.bjitgroup.com/issues/660848) | Apply the feature freeze and triage the remaining release fixes | 24 Dec | 24 Dec | 1 | `W4-S4-T5` |
| `W4-S5-T2` · [#660849](https://redmine.bjitgroup.com/issues/660849) | Rehearse the live release, alert, recovery, and teardown sequence | 24 Dec | 24 Dec | 2 | `W4-S5-T1` |
| `W4-S5-T3` · [#660850](https://redmine.bjitgroup.com/issues/660850) | Prepare the release declaration and the client presentation slides | 24 Dec | 24 Dec | 2 | `W4-S4-T5` |
| `W4-S5-T4` · [#660851](https://redmine.bjitgroup.com/issues/660851) | Tag the final release and submit the declaration and slides in Redmine | 24 Dec | 24 Dec | 2.5 | `W4-S5-T1`, `W4-S5-T2`, `W4-S5-T3` |
| `W4-S5-T5` · [#660855](https://redmine.bjitgroup.com/issues/660855) | Publish the final reflection and reconcile Redmine closures and time logs | 24 Dec | 24 Dec | 1 | `W5-S1-T3` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W4-S5-T1 · Apply the feature freeze and triage the remaining release fixes

- **Goal.** Keep the final review focused on the agreed release scope
- **Approach.** Record the feature freeze and review remaining work against the permitted fixes, documentation, and cleanup categories.
- **Done when.** Feature freeze is recorded and any permitted fixes have linked tickets
- **Evidence.** Freeze note and release issue list

#### W4-S5-T2 · Rehearse the live release, alert, recovery, and teardown sequence

- **Goal.** Make the handover repeatable within the presentation slot
- **Approach.** Run through the 20-minute session, verify the presenter’s checklist, and review the owned AWS inventory and destroy plan for the live cleanup.
- **Done when.** The rehearsal covers the requested live scenarios and the cleanup plan targets project resources
- **Evidence.** Timed rehearsal checklist and reviewed teardown plan

#### W4-S5-T3 · Prepare the release declaration and the client presentation slides

- **Goal.** Prepare the final submission package
- **Approach.** Draft the production version list, measured service level, recovery results, cost, and known issues. Create a presentation with at most eight slides.
- **Done when.** The draft declaration matches the verified platform and the slide count is eight or fewer
- **Evidence.** Release declaration draft and slide deck

#### W4-S5-T4 · Tag the final release and submit the declaration and slides in Redmine

- **Goal.** Lock the handover release and preserve submission evidence
- **Approach.** Record the exact production digests and versions, verify the final release tag, and submit the declaration and slides by the final freeze.
- **Done when**
  - The tag identifies the reviewed release
  - The final declaration and slides are submitted by the confirmed final-freeze deadline
- **Evidence.** Git tag, digest list, and Redmine submission links

#### W4-S5-T5 · Publish the final reflection and reconcile Redmine closures and time logs

- **Goal.** Complete the individual project handover
- **Approach.** Record what worked, what should change, and the hardest issue resolved. Finish genuine time entries and close tickets with evidence attached.
- **Done when.** The reflection is posted and ticket status and time logs match the actual work
- **Evidence.** Reflection note, final Redmine statuses, and time entries

</details>

## Week 5 · Project Handover and Resource Cleanup

`W5` · [#664665](https://redmine.bjitgroup.com/issues/664665) · 24 Dec – 29 Dec · 4.5 h planned across tasks

### W5-S1 · Project delivery to client on presentation day

[#664673](https://redmine.bjitgroup.com/issues/664673) · Parent `W5` · 24 Dec – 29 Dec · 8 h story estimate in Redmine, 4.5 h across its three tasks

- **Goal.** Verify the frozen release, demonstrate the service and its recovery, and tear down owned AWS resources at the end of the assigned slot.
- **Done when.** The presentation and post-destroy inventory are available, and cleanup evidence is posted. The Week 4 reflection uses the actual handover outcome.

| WBS · Redmine | Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | --- | ---: | --- |
| `W5-S1-T1` · [#660852](https://redmine.bjitgroup.com/issues/660852) | Verify the frozen release and prepare the live handover environment | 24 Dec | 24 Dec | 1.5 | `W4-S5-T4` |
| `W5-S1-T2` · [#660853](https://redmine.bjitgroup.com/issues/660853) | Present LearnHub and demonstrate delivery, alerting, and recovery to the client | 24 Dec | 24 Dec | 1 | `W5-S1-T1` |
| `W5-S1-T3` · [#660854](https://redmine.bjitgroup.com/issues/660854) | Start AWS teardown live and verify that no billable resources remain | 29 Dec | 29 Dec | 2 | `W5-S1-T2` |

<details>
<summary>Task goals, acceptance criteria, and evidence</summary>

#### W5-S1-T1 · Verify the frozen release and prepare the live handover environment

- **Goal.** Have the live platform ready before the presentation
- **Approach.** Start the approved environment before the slot, confirm health and demo credentials, and verify the presubmitted release and evidence links.
- **Done when.** The reviewed release is healthy and each demo entry point is available
- **Evidence.** Pre-demo readiness checklist and final release reference

#### W5-S1-T2 · Present LearnHub and demonstrate delivery, alerting, and recovery to the client

- **Goal.** Demonstrate the platform and explain its trade-offs
- **Approach.** Present service level, recovery results, and cost. Use the reviewed demonstration procedure and release artifacts prepared before the freeze, then answer the instructor’s questions.
- **Done when.** The application, a production change, alerting, and recovery are shown within the allocated session
- **Evidence.** Presentation notes and live demo evidence

#### W5-S1-T3 · Start AWS teardown live and verify that no billable resources remain

- **Goal.** Remove project AWS resources and prove cleanup
- **Approach.** Run the reviewed project-scoped destroy at the end of the presentation. Check the allocated region and account inventory for attributable resources and document any Cost Explorer lag.
- **Done when**
  - No owned billable resources remain after verification
  - Cleanup evidence is posted the same day
- **Evidence.** Destroy output, post-destroy inventory, and Redmine evidence link

</details>

## Checkpoint coverage

| Milestone | Reference date | Deliverable or requirement | WBS items | Evidence to show | Source |
| --- | --- | --- | --- | --- | --- |
| Kickoff | 1 Dec | Project selection and private GitHub access | `W1-S1-T1`, `W1-S1-T2`, `W1-S1-T3` | Selection entry, invitation evidence, and application-only first commit. | Timeline |
| Kickoff | 1 Dec | Private Redmine project | `W1-S1-T4` | Assigned Redmine project and tracker availability. | Redmine |
| Checkpoint 1 | 4 Dec | Local application demo | `W1-S2`, `W1-S5-T2` | Local runtime and end-to-end instructor-to-student evidence. | Timeline |
| Checkpoint 1 | 4 Dec | BRD, WBS, Project Plan, and Technical Specification v1 | `W1-S3-T1`, `W1-S3-T2`, `W1-S3-T3`, `W1-S3-T4` | Document links, technical baseline, and the dated project schedule. | Timeline |
| Checkpoint 1 | 4 Dec | Redmine work hierarchy and checkpoint submission | `W1-S3-T5`, `W1-S5-T1` | One epic per week with stories and tasks, plus an evidence page before the meeting. | Redmine |
| Checkpoint 1 | 4 Dec | Databricks account and one completed data-path test | `W1-S4` | Workspace, private S3 object, Unity Catalog file, and successful job run. | Data Engineering |
| Checkpoint 2 | 11 Dec | Must-have 1 · Local DEV and AWS PROD | `W2-S1-T4`, `W2-S2-T5`, `W2-S3-T2` | Passing smoke workflows in the local VM and assigned AWS environment. | Handbook |
| Checkpoint 2 | 11 Dec | Must-have 2 · Rebuild both environments from code | `W2-S1-T5`, `W2-S2-T1`, `W2-S2-T8` | Clean DEV provisioning proof, AWS Terraform run, and verified PROD rebuild sequence. | Handbook |
| Checkpoint 2 | 11 Dec | Must-have 3 · All services on Kubernetes | `W2-S1-T3`, `W2-S1-T4`, `W2-S2-T3` | K3s workload and persistent-volume health in both environments. | Handbook |
| Checkpoint 2 | 11 Dec | AWS instance, names, ownership, and tags | `W2-S2-T1`, `W2-S2-T6` | Assigned region, one t3a.medium, gp3 up to 30 GB, required names, tags, and role boundaries. | AWS |
| Checkpoint 2 | 11 Dec | Checkpoint evidence page | `W2-S3-T1` | Working evidence and requirement mapping posted before the review. | Timeline |
| Checkpoint 3 | 18 Dec | Must-have 4 · Safe automatic release and rollback | `W3-S1`, `W3-S3-T3` | Service-scoped CI, scan evidence, same-digest promotion, approval, and rollback probe results. | Handbook |
| Checkpoint 3 | 18 Dec | Must-have 5 · Service health, alerting, and measured service level | `W3-S2`, `W3-S3-T3` | Health dashboard, delivered alert, and measured SLI against the agreed target. | Handbook |
| Checkpoint 3 | 18 Dec | Checkpoint evidence and Victory Day shutdown | `W3-S3-T1`, `W3-S3-T2` | Verified stop before Dec 16 and operational evidence linked before the review. | Timeline |
| Checkpoint 4 | 24 Dec | Must-have 6 · Backup, restore, and failure recovery | `W4-S1`, `W4-S4-T2` | Successful restores and failure drill with measured recovery time and data loss. | Handbook |
| Checkpoint 4 | 24 Dec | Must-have 7 · Least privilege, secrets, and network exposure | `W4-S3-T2`, `W4-S4-T3` | Scoped access, private data services, secret handling checks, and documented findings. | Handbook |
| Checkpoint 4 | 24 Dec | Must-have 8 · Automated daily business reporting | `W3-S4`, `W4-S2` | Daily dashboard, job history, failure email, deduplicated reruns, backfill, and rebuild from raw. | Data Engineering |
| Checkpoint 4 | 24 Dec | Must-have 9 · Known and controlled AWS costs | `W2-S2-T4`, `W4-S3-T1`, `W4-S3-T3` | Workday shutdown automation, cost checks, and a monthly estimate with assumptions. | AWS |
| Checkpoint 4 | 24 Dec | Must-have 10 · Operational handover documents | `W4-S3-T3`, `W4-S4-T1`, `W4-S4-T2`, `W4-S4-T3` | Runbook, Recovery Plan and Test Report, Cost Report, final Technical Specification, and Decision Records. | Timeline |
| Checkpoint 4 | 24 Dec | Checkpoint evidence and Christmas shutdown | `W4-S4-T4`, `W4-S4-T5` | Requirements 6–10 linked before the review and stop confirmed before Dec 25. | Timeline |

## Checkpoint 4 document readiness

Checked against the Redmine tasks, the Academy documentation guideline, and the working-tree evidence on **24 December 2026**. Redmine marked the cost, security, backup, restore, broker and reporting evidence tasks Resolved at the time of the read. The runbook, recovery report, final specification, evidence page and checkpoint review tasks were still Assigned.

| Deliverable | Readiness | Evidence or remaining work |
| --- | --- | --- |
| Operations Runbook · [#660843](https://redmine.bjitgroup.com/issues/660843) | **Written locally** | [Runbook and review checklist](06-runbook.md) cover deploy, rollback, alerts, teardown/rebuild and data-job recovery. Publish the reviewed version and link it in Redmine. |
| Recovery Plan and Test Report · [#660844](https://redmine.bjitgroup.com/issues/660844) | **Can be written now** | Consolidate [backup #660834](https://redmine.bjitgroup.com/issues/660834), [database restore #660835](https://redmine.bjitgroup.com/issues/660835) and [broker drill #660836](https://redmine.bjitgroup.com/issues/660836) as `docs/07-recovery.md`. Distinguish the isolated database RTO **5m 19s**, recovery-point age **~4h 11m**, and **166 matching records** from broker and PROD rollback results. Include transient broker queue recovery limits. |
| AWS Cost Report · [#660842](https://redmine.bjitgroup.com/issues/660842) | **Written locally** | [Cost Report](aws-cost-report.md) includes the two checks, service and daily breakdowns, forecasts, and the monthly assumptions. The Academy naming convention for the published document is `docs/08-cost-report.md`. |
| Final Technical Specification and ADRs · [#660845](https://redmine.bjitgroup.com/issues/660845) | **Can be finalized now** | [ADR index](adr/README.md) covers the current choices. Update the [TSD](04-technical-specification.md) against current source and the [editable architecture](diagrams/architecture-v1.drawio). Replace planned reporting and prior host-cron descriptions with current deployment, monitoring, backup and analytics behavior. Record effective Grafana retention and publisher permissions as verification or remediation items where evidence is still open. |
| Checkpoint 4 evidence page · [#660846](https://redmine.bjitgroup.com/issues/660846) | **Can be assembled now** | Link the evidence for requirements 6–10, scheduled backup and Databricks job history, and the finalized document package. Publication depends on the reviewed files and working private links. |
| Readiness demo and Christmas shutdown · [#660847](https://redmine.bjitgroup.com/issues/660847) | **Requires observed event and review** | Schedule configuration is available. Attach the actual 24 December stop event or authorized schedule evidence and record reviewer feedback. |
| Release declaration and slides · [#660850](https://redmine.bjitgroup.com/issues/660850) · [#660851](https://redmine.bjitgroup.com/issues/660851) | **Draftable now** | Document the current verified release as the candidate. The final declaration requires the accepted tag, digest set, measured results, costs and known issues. Label the SLI observation window and vantage precisely. The workspace evidence does not establish a scored 480-slot external window. |
| Presentation, cleanup proof and reflection · [#660853](https://redmine.bjitgroup.com/issues/660853) · [#660854](https://redmine.bjitgroup.com/issues/660854) · [#660855](https://redmine.bjitgroup.com/issues/660855) | **Requires actual handover** | Prepare the checklist now. The completed proof needs the live presentation, approved AWS destroy, post-destroy inventory, reflection and actual time entries. |

## Release and handover milestone references

The original workbook follows the **Project Deliverables and Timeline**, which places feature freeze on **28 December**, final freeze on **29 December**, and handover on **30 December**. The **Documentation Guideline** instead lists **24 December at 17:00** for the release declaration and slides and lists **28 or 29 December** as the presentation day for cleanup and reflection. Confirm the effective deadlines and assigned slot with the engineering lead. The dates below reproduce the workbook’s milestone references.

| Milestone | Reference date | Deliverable or requirement | WBS items | Evidence to show | Source |
| --- | --- | --- | --- | --- | --- |
| Feature freeze | 28 Dec | Restrict changes and prepare the handover | `W4-S5-T1`, `W4-S5-T2`, `W4-S5-T3` | Freeze note, rehearsed live sequence, and draft release documents. | Timeline |
| Final freeze | 29 Dec | Tag release and submit declaration and slides | `W4-S5-T4` | Git tag and submitted production declaration and presentation of at most eight slides. | Timeline |
| Handover | 30 Dec | Present LearnHub and begin teardown live | `W5-S1-T1`, `W5-S1-T2`, `W5-S1-T3` | Application, PROD release, alert, and recovery demo followed by verified teardown. | Timeline |
| Handover | 30 Dec | Post cleanup proof, reflection, and time logs | `W5-S1-T3`, `W4-S5-T5` | No owned billable resources remain and Redmine contains cleanup proof, reflection, and accurate time entries. | Timeline |
