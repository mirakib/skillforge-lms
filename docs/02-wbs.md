# LearnHub Work Breakdown Structure

**Version 2.2 · 24 December 2026 · Checkpoint 4 handover documents and release verification**

The plan groups work by delivery week. Weekly estimates are the original planning totals, including administrative work omitted from the tables. Dates are planned dates in December 2026.

## Delivery epics

| Epic | Planned start | Planned due | Est. h | Checkpoint |
| --- | --- | --- | ---: | --- |
| Establish the project baseline and demonstrate LearnHub locally | 1 Dec | 4 Dec | 26.8 | Checkpoint 1 · 4 Dec |
| Build reproducible K3s environments for local DEV and AWS PROD | 7 Dec | 11 Dec | 37.1 | Checkpoint 2 · 11 Dec |
| Demonstrate safe production releases and service observability | 14 Dec | 18 Dec | 33 | Checkpoint 3 · 18 Dec |
| Prove operational readiness and complete the client handover | 21 Dec | 24 Dec | 38.33 | Checkpoint 4 · 24 Dec |
| Project Handover and Resource Cleanup | 24 Dec | 29 Dec | 4.5 | Presentation and resource cleanup |

## Planned handover dates

The live demonstration follows the assigned presentation slot. The plan allocated two hours for approved AWS teardown on 29 December and one hour for reflection after cleanup.

| Week 4 due date | Task effort grouped by due date |
| --- | ---: |
| 21 Dec | 7.5 h |
| 22 Dec | 7 h |
| 23 Dec | 8 h |
| 24 Dec | 15.83 h |
| **Week 4 total** | **38.33 h** |

The 24 December Week 4 due-date total includes the 1 h reflection. Week 5 separately has 2.5 h placed on 24 December and 2 h on 29 December. This is a due-date load, so reconcile the final freeze and live handover slots before treating it as a daily work schedule.

## Week 1 · Establish the project baseline and demonstrate LearnHub locally

1 Dec – 4 Dec · 26.8 h planned

- **Goal**
  - Confirm scope, project ownership, and kickoff deliverables
  - Present a working LMS and obtain approval for the delivery plan
- **Approach.** Set up the private repository, demonstrate the local application, prepare the four planning documents, and test the Databricks path once.
- **Done when**
  - The local demo, planning package, and one-time pipeline test are complete before the checkpoint
  - Instructor approval or follow-up actions are recorded

### LearnHub is registered and the private project workspace is ready

1 Dec – 3 Dec · 3.8 h planned

- **Goal.** Establish project ownership and the application-only code baseline
- **Approach.** Register the application, create the private repository, and grant the instructor access.
- **Done when.** Selection is recorded, the instructor can access the repository, and the baseline commit contains application code only

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Register LearnHub in the application selection sheet | 1 Dec | 1 Dec | 0.3 | — |
| Create the private GitHub repository and invite the instructor | 1 Dec | 1 Dec | 1 | — |
| Review repository and commit the application-code baseline | 1 Dec | 3 Dec | 1.5 | Create the private GitHub repository and invite the instructor |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Register LearnHub in the application selection sheet

- **Goal.** Make application selection traceable
- **Approach.** Record LearnHub as the proposed microservices application for the final project.
- **Done when.** The selection entry identifies LearnHub and its application category

#### Create the private GitHub repository and invite the instructor

- **Goal.** Provide controlled access to the project source
- **Approach.** Set up the repository for LearnHub and add the instructor as a collaborator.
- **Done when**
  - Repository visibility is private
  - The instructor invitation has been sent or accepted

#### Review repository and commit the application-code baseline

- **Goal**
  - Establish a reviewable code baseline
  - Exclude local secrets and non-application files
- **Approach.** Review the staged source and dependencies before committing the initial application baseline. Keep local container and platform files outside the initial code-only commit.
- **Done when**
  - The first commit contains application code only
  - The staged file list contains no secrets or platform code

</details>

### LearnHub runs locally and its core workflow is ready to demonstrate

2 Dec – 3 Dec · 5 h planned

- **Goal.** Demonstrate a functioning learning management system on the local machine
- **Approach.** Start the available local runtime, check its services, and walk through the real instructor and student workflow.
- **Done when.** A course can be published, enrolled in, completed, and confirmed with an in-app notification

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Configure LearnHub locally and verify that each service starts | 2 Dec | 3 Dec | 3 | Review repository and commit the application-code baseline |
| Demonstrate the instructor-to-student workflow in the local application | 2 Dec | 3 Dec | 2 | Configure LearnHub locally and verify that each service starts |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Configure LearnHub locally and verify that each service starts

- **Goal.** Make LearnHub accessible on the local machine
- **Approach.** Set the required local environment and start the four APIs, the frontend, and their dependencies using the available local runtime.
- **Done when**
  - The frontend opens locally
  - The service and data dependency checks succeed

#### Demonstrate the instructor-to-student workflow in the local application

- **Goal.** Prove the core path uses the running services
- **Approach.** Publish a course with lessons as an instructor, then enroll and complete it as a student.
- **Done when**
  - The instructor can view student completion
  - The student reaches 100% and receives an in-app notification

</details>

### The instructor can review the project scope, schedule, and technical design

1 Dec – 4 Dec · 11.5 h planned

- **Goal.** Provide the four checkpoint documents
- **Approach.** Write the scope, WBS, project schedule, and technical specification using the assignment documents and the verified application baseline.
- **Done when.** The four documents are available for review

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Draft the business requirements and checkpoint acceptance criteria | 2 Dec | 3 Dec | 2.5 | — |
| Build the four-epic WBS with dated stories and tasks | 2 Dec | 2 Dec | 2.5 | Draft the business requirements and checkpoint acceptance criteria |
| Prepare the project schedule with milestones, risks, and dependencies | 1 Dec | 4 Dec | 2 | Build the four-epic WBS with dated stories and tasks |
| Draft Technical Specification v1 for the LearnHub application and platform | 3 Dec | 3 Dec | 2.5 | Configure LearnHub locally and verify that each service starts |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Draft the business requirements and checkpoint acceptance criteria

- **Goal.** Create a shared definition of project scope
- **Approach.** Write the BRD with the target audience, local application scope, environment requirements, and measurable checkpoint outcomes.
- **Done when**
  - All ten handbook must-haves map to observable outcomes
  - Application boundaries are stated

#### Build the four-epic WBS with dated stories and tasks

- **Goal.** Make the full scope schedulable and traceable
- **Approach.** Break the instructor checkpoints into WBS rows with dates, dependencies and estimates.
- **Done when**
  - Each work package belongs to a delivery week
  - Each task is at most eight hours and uses a working date

#### Prepare the project schedule with milestones, risks, and dependencies

- **Goal.** Set realistic dates for all checkpoints and freezes
- **Approach.** Use the instructor calendar to set the delivery schedule, identify external dependencies, and assign mitigations and review dates.
- **Done when**
  - The schedule includes holidays, freezes, and handover
  - The key dependencies and risks have owners or responses

#### Draft Technical Specification v1 for the LearnHub application and platform

- **Goal.** Give reviewers a technical baseline to approve
- **Approach.** Document service interfaces, database boundaries, asynchronous delivery, and proposed DEV and PROD architecture.
- **Done when.** The specification identifies all services, their data ownership, and planned deployment choices

</details>

### A sample enrollment export completes the required Databricks data path

4 Dec · 4.5 h planned

- **Goal.** Test the required cloud data handoff early with a small sample
- **Approach.** Use a private workspace and a minimal, approved S3 path for a single end-to-end test.
- **Done when.** A sample reaches S3, Unity Catalog, and a successful Databricks job

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Create the Databricks Free Edition workspace and prepare a safe sample | 4 Dec | 4 Dec | 1 | Register LearnHub in the application selection sheet |
| Run one sample export through S3, Unity Catalog, and Databricks | 4 Dec | 4 Dec | 3.5 | Create the Databricks Free Edition workspace and prepare a safe sample |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Create the Databricks Free Edition workspace and prepare a safe sample

- **Goal.** Prepare inputs for the first-week feasibility test
- **Approach.** Set up the assigned individual workspace and prepare a small sample of enrollment events without personal details.
- **Done when.** The workspace is accessible and the sample contains no names or email addresses

#### Run one sample export through S3, Unity Catalog, and Databricks

- **Goal.** Prove the export-to-job path before Checkpoint 1
- **Approach.** With assigned AWS access, prepare a minimal private S3 location from code, preserve the raw sample, push the same file to a Unity Catalog volume, and execute the test job.
- **Done when**
  - A date-partitioned S3 object and matching volume file exist
  - The Databricks job reads them successfully without exposing credentials

</details>

### The instructor can review Checkpoint 1 and record a decision

4 Dec · 2 h planned

- **Goal.** Present the local demo and agree the delivery plan
- **Approach.** Demonstrate the application and discuss the plan with the instructor.
- **Done when.** The instructor has reviewed the plan and identified any follow-up

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Present the local application and record the instructor’s plan decision | 4 Dec | 4 Dec | 1 | — |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Present the local application and record the instructor’s plan decision

- **Goal.** Capture the decision and any follow-up work
- **Approach.** Demonstrate the live LearnHub workflow and request approval for the project approach and scope.
- **Done when.** The review result and any required changes are recorded

</details>

## Week 2 · Build reproducible K3s environments for local DEV and AWS PROD

7 Dec – 11 Dec · 37.1 h planned

- **Goal**
  - Run the complete LearnHub stack in both environments
  - Verify that DEV and PROD can be recreated from code
- **Approach.** Build application images and deploy Kubernetes manifests in a local VM and on the assigned single-node AWS host. Provision AWS through Terraform and record the instance, access, naming, and storage decisions.
- **Done when**
  - Both environments complete the same smoke workflow and all services are healthy
  - The deployments pass ownership and configuration checks

### The complete LearnHub stack runs on the local DEV K3s cluster

7 Dec – 10 Dec · 16.5 h planned

- **Goal.** Make container builds and the DEV environment repeatable
- **Approach.** Package each application service, build the local VM, and deploy the K3s manifests.
- **Done when.** The entire stack is healthy and the DEV environment can be recreated from code

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Build independently deployable images for all LearnHub application services | 7 Dec | 7 Dec | 3.5 | Present the local application and record the instructor’s plan decision |
| Provision the local DEV virtual machine and install single-node K3s from code | 7 Dec | 7 Dec | 3.5 | Present the local application and record the instructor’s plan decision |
| Define application workloads, internal services, and persistent storage for DEV and PROD | 8 Dec | 8 Dec | 4.5 | Build independently deployable images for all LearnHub application services; Provision the local DEV virtual machine and install single-node K3s from code |
| Deploy LearnHub to DEV and run the application smoke workflow | 8 Dec | 8 Dec | 3 | Define application workloads, internal services, and persistent storage for DEV and PROD |
| Recreate DEV from source and record the environment setup steps | 10 Dec | 10 Dec | 2 | Deploy LearnHub to DEV and run the application smoke workflow |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Build independently deployable images for all LearnHub application services

- **Goal**
  - Make service builds reproducible
  - Check that each application image starts independently
- **Approach.** Prepare local Dockerfiles and build each of the four API images and the frontend using pinned dependencies and appropriate runtime images.
- **Done when**
  - All five images build successfully and expose their expected health or HTTP port
  - Runtime users and build inputs are documented

#### Provision the local DEV virtual machine and install single-node K3s from code

- **Goal.** Make DEV repeatable on the local machine
- **Approach.** Prepare version-controlled machine and bootstrap definitions for the local DEV host. Capture the K3s version and validate its initial state.
- **Done when.** The VM can be created from the definitions and the K3s node reports Ready

#### Define application workloads, internal services, and persistent storage for DEV and PROD

- **Goal**
  - Package the complete stack for K3s
  - Set initial resource requests and service boundaries
- **Approach.** Create shared Kubernetes manifests with environment-specific settings for the frontend, APIs, PostgreSQL, MongoDB, and RabbitMQ. Provide the database bootstrap job, cluster DNS, health probes, and storage claims. Route DEV browser traffic through bundled Traefik to the frontend Service.
- **Done when**
  - Manifests validate and reference images and configuration for every service
  - Private dependencies use cluster networking and state uses persistent claims

#### Deploy LearnHub to DEV and run the application smoke workflow

- **Goal.** Prove the full stack runs inside DEV K3s
- **Approach.** Apply the manifests to the local VM, check workload readiness, and exercise publishing, enrollment, and notification delivery.
- **Done when**
  - All application services are ready
  - The instructor-to-student smoke workflow passes in DEV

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

#### Recreate DEV from source and record the environment setup steps

- **Goal.** Prove environment reproducibility
- **Approach.** Recreate the DEV environment or an isolated equivalent from the documented definitions. Use the DEV deploy script and verify application readiness and access through Traefik.
- **Done when.** A clean deployment succeeds using repository code and documented inputs

</details>

### The complete LearnHub stack runs on the assigned AWS PROD node

9 Dec – 11 Dec · 17.6 h planned

- **Goal.** Provision the AWS environment through Terraform and deploy LearnHub to K3s
- **Approach.** Create a tagged single-node platform, configure private registry access, then deploy and check the application.
- **Done when.** The learner workflow succeeds in PROD and required AWS ownership constraints are verified

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Provision the approved AWS network, registry, and K3s instance with Terraform | 9 Dec | 10 Dec | 4 | Present the local application and record the instructor’s plan decision |
| Bootstrap K3s on the AWS node and publish approved application images | 9 Dec | 10 Dec | 3.5 | Provision the approved AWS network, registry, and K3s instance with Terraform; Build independently deployable images for all LearnHub application services |
| Deploy LearnHub to AWS PROD with private stateful services | 10 Dec | 11 Dec | 3.5 | Bootstrap K3s on the AWS node and publish approved application images; Deploy LearnHub to DEV and run the application smoke workflow |
| Automate the AWS workday start and shutdown schedule and verify recovery | 10 Dec | 10 Dec | 2 | Deploy LearnHub to AWS PROD with private stateful services |
| Run the PROD smoke workflow and check single-node resource headroom | 11 Dec | 11 Dec | 2 | Deploy LearnHub to AWS PROD with private stateful services |
| Audit AWS tags and record the second Week 2 cost check | 11 Dec | 11 Dec | 1 | Capture the first AWS cost and ownership baseline for PROD |
| Capture the first AWS cost and ownership baseline for PROD | 9 Dec | 10 Dec | 0.3 | Provision the approved AWS network, registry, and K3s instance with Terraform |
| Verify the PROD Terraform plan and document the rebuild sequence | 11 Dec | 11 Dec | 1.3 | Run the PROD smoke workflow and check single-node resource headroom |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Provision the approved AWS network, registry, and K3s instance with Terraform

- **Goal.** Create the PROD footprint from code
- **Approach.** Use Singapore, tagged resources, one t3a.medium, and up to 30 GB of gp3. Configure the assigned network range, required names, IAM boundaries, and remote state within the approved AWS services. [Terraform provisioning guide](../infra/terraform/run-instruction.md)
- **Done when**
  - Terraform creates only approved resources with required names and tags
  - Access uses scoped roles and the approved administration path
- **Verified 10 Dec 2026.** Terraform added 21 resources in Singapore with no replacements or deletions. EC2 instance `i-02b3ca3bbbed3fc27` was running, passed both AWS health checks, and reported `Online` in Systems Manager. Outbound TCP 80 and 443 each carried all five required tags, and all six workday schedules were enabled. A follow-up Terraform plan reported no changes.

#### Bootstrap K3s on the AWS node and publish approved application images

- **Goal.** Prepare PROD to deploy a verified build
- **Approach.** Configure K3s and private registry access on the assigned instance. Publish the application images and pin deployments to immutable digests.
- **Done when.** The AWS node reports Ready and can pull the required application images from ECR
- **Bootstrap verified 10 Dec 2026.** The K3s node reached `Ready`, Traefik completed its rollout, and the bootstrap created the `learnhub-prod` namespace and `learnhub-local-retain` StorageClass.

#### Deploy LearnHub to AWS PROD with private stateful services

- **Goal.** Run the full stack on the permitted AWS node
- **Approach.** Apply the production manifests, bootstrap the databases, wire service-specific configuration and secret references, and enable the approved frontend routing path.
- **Done when**
  - Workloads are healthy and the frontend is reachable through the approved route
  - Data dependencies remain internal and persistent

#### Automate the AWS workday start and shutdown schedule and verify recovery

- **Goal.** Control compute spend and restore availability automatically
- **Approach.** Configure the instance schedule from code in the project time zone. Test a controlled stop and start and observe service readiness and data retention.
- **Done when**
  - The instance stops and restarts on the intended schedule
  - LearnHub returns healthy with its data after restart

#### Run the PROD smoke workflow and check single-node resource headroom

- **Goal.** Verify usable PROD and capture a sizing baseline
- **Approach.** Exercise the same application workflow as DEV while checking CPU, memory, disk, and container restarts on the single node.
- **Done when**
  - The smoke workflow passes
  - The report records measured resource usage and any constraints

#### Audit AWS tags and record the second Week 2 cost check

- **Goal.** Check ownership and keep AWS costs visible
- **Approach.** Compare the resource inventory and current usage against the assigned region, tags, and instance policy. Reconcile the second review with the first cost baseline.
- **Done when**
  - All owned resources have the required tags
  - Two dated cost checks and any data lag are recorded

#### Capture the first AWS cost and ownership baseline for PROD

- **Goal.** Establish the baseline for later cost checks
- **Approach.** Record available Cost Explorer data and the project-tagged resource inventory at the time of initial provisioning.
- **Done when.** The first cost review records dated results or the expected billing delay

#### Verify the PROD Terraform plan and document the rebuild sequence

- **Goal.** Make the production rebuild repeatable
- **Approach.** Compare the deployed resources with Terraform state and record the code-driven bootstrap and application deployment sequence needed to reproduce PROD.
- **Done when**
  - The second Terraform plan records any drift
  - The rebuild notes link the infrastructure and deployment definitions

</details>

### Checkpoint 2 can verify both environments and their rebuild instructions

11 Dec · 3 h planned

- **Goal.** Confirm environment parity before the review
- **Approach.** Compare application releases, validate access, check the AWS inventory, and demonstrate both environments.
- **Done when.** Checkpoint 2 covers the DEV and PROD requirements for deployment and rebuilds

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Demonstrate both deployed K3s environments at Checkpoint 2 | 11 Dec | 11 Dec | 1 | — |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Demonstrate both deployed K3s environments at Checkpoint 2

- **Goal.** Confirm the platform milestone
- **Approach.** Walk through DEV and PROD, show the application and service state, and log the instructor’s decision.
- **Done when.** Both environments are demonstrated and feedback is recorded

</details>

## Week 3 · Demonstrate safe production releases and service observability

14 Dec – 18 Dec · 33 h planned

- **Goal**
  - Promote a tested, scanned image from DEV to PROD with approval
  - Prove rollback, per-service visibility, and a measured service level
- **Approach.** Automate service-specific builds and promotion by digest. Add a lightweight monitoring and alerting path that fits the single-node platform.
- **Done when**
  - A one-service release reaches PROD through the approval gate
  - A bad stateless release rolls back under traffic without an observed outage
  - Health, a delivered alert, and service-level measurements are shown

### A tested service release reaches PROD and can be safely rolled back

14 Dec – 17 Dec · 13.5 h planned

- **Goal.** Automate a one-service release and roll it back under traffic
- **Approach.** Use service-scoped pipeline jobs with tests and security checks, promote by digest, and validate rollback with continuous requests.
- **Done when.** The same digest reaches DEV and PROD and healthy responses continue during the tested stateless rollback

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Configure service-scoped CI with targeted tests and container builds | 14 Dec | 14 Dec | 3.5 | Demonstrate both deployed K3s environments at Checkpoint 2 |
| Scan candidate images and publish approved image digests | 14 Dec | 14 Dec | 2.5 | Configure service-scoped CI with targeted tests and container builds |
| Promote the tested DEV image digest through an approval-controlled PROD release | 15 Dec | 15 Dec | 4 | Scan candidate images and publish approved image digests |
| Exercise a bad stateless release and roll back while probing availability | 17 Dec | 17 Dec | 3.5 | Promote the tested DEV image digest through an approval-controlled PROD release |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Configure service-scoped CI with targeted tests and container builds

- **Goal.** Make single-service changes independently releasable
- **Approach.** Trigger only the affected service builds when service paths change and account for shared code changes. Run the appropriate tests before publishing any artifact.
- **Done when.** An application change runs only its intended jobs and a failing test stops the build from progressing

#### Scan candidate images and publish approved image digests

- **Goal.** Make security checks and image identity traceable
- **Approach.** Scan the built artifact, apply the agreed policy gate, and publish permitted signed-off artifacts to ECR by digest.
- **Done when**
  - A policy failure prevents promotion
  - A passing artifact has a recorded digest and scan result

#### Promote the tested DEV image digest through an approval-controlled PROD release

- **Goal**
  - Automate releases with a review gate
  - Preserve the tested artifact across environments
- **Approach.** Update the version-controlled deployment references, run DEV smoke checks, and require approval before the release workflow promotes the exact digest to PROD.
- **Done when**
  - DEV and PROD report the same digest
  - Approval is recorded and deployment runs without manual edits

#### Exercise a bad stateless release and roll back while probing availability

- **Goal.** Demonstrate rollback under traffic without an observed outage
- **Approach.** Use a controlled stateless release failure, preserve the ready revision, and restore the previous digest with the documented rollback path. Keep a continuous HTTP probe running throughout.
- **Done when**
  - The previous digest is restored
  - Probe results show zero failed requests during the measured test interval

</details>

### An operator can see service health and receive an actionable alert

14 Dec – 18 Dec · 8.5 h planned

- **Goal.** Make service health and one measured service level visible
- **Approach.** Collect health and structured signals, define a service-level target, and trigger a controlled alarm.
- **Done when.** A dashboard shows every service, an alert is received, and an SLI result is recorded

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Define the service-level target and the signals for every LearnHub service | 14 Dec | 17 Dec | 2 | Run the PROD smoke workflow and check single-node resource headroom |
| Publish health checks, structured logs, and an operator dashboard | 15 Dec | 15 Dec | 3 | Define the service-level target and the signals for every LearnHub service |
| Trigger a controlled service failure and verify alert delivery and recovery | 17 Dec | 17 Dec | 2 | Publish health checks, structured logs, and an operator dashboard |
| Measure the agreed service-level indicator and record the result | 18 Dec | 18 Dec | 1.5 | Publish health checks, structured logs, and an operator dashboard; Trigger a controlled service failure and verify alert delivery and recovery |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Define the service-level target and the signals for every LearnHub service

- **Goal.** Make health coverage and client expectations measurable
- **Approach.** Agree a probe, measurement window, and target for critical learner availability. List health and alert signals for the frontend, four APIs, and backing services.
- **Done when.** The SLI, target, measurement window, and monitored components are documented

#### Publish health checks, structured logs, and an operator dashboard

- **Goal.** Give operators one view of application health
- **Approach.** Collect readiness and dependency signals, organize them in a dashboard, and apply the required seven-day log retention policy.
- **Done when.** The dashboard displays each service with timestamped health and logs are subject to the agreed retention

#### Trigger a controlled service failure and verify alert delivery and recovery

- **Goal.** Prove the alert reaches its intended recipient
- **Approach.** Induce an isolated failure, check delivery through the configured alerts, and restore the component after capturing timestamps.
- **Done when**
  - The alert contains the affected service and failure time
  - The dashboard shows recovery after remediation

#### Measure the agreed service-level indicator and record the result

- **Goal.** Report performance against the agreed target
- **Approach.** Use the agreed window to calculate the service-level result and state the observed interval and any gaps.
- **Done when.** The measured SLI is reported with its target, source, and sample window

</details>

### Checkpoint 3 can verify the release path and operational signals

15 Dec – 18 Dec · 4 h planned

- **Goal.** Show the automated release, rollback, and health monitoring to the client
- **Approach.** Demonstrate the release and monitoring scenarios.
- **Done when.** Requirements 4 and 5 are demonstrated and feedback is recorded

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Confirm pre-holiday AWS shutdown and record the midweek cost check | 15 Dec | 15 Dec | 1 | Automate the AWS workday start and shutdown schedule and verify recovery |
| Demonstrate a safe production change and an operational alert at Checkpoint 3 | 18 Dec | 18 Dec | 1.5 | — |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Confirm pre-holiday AWS shutdown and record the midweek cost check

- **Goal.** Honor the holiday shutdown and track spend
- **Approach.** Confirm the scheduled stop before Victory Day and check current usage in Cost Explorer while recording any reporting lag.
- **Done when**
  - The Dec 15 stop is covered by the schedule
  - A dated cost check is recorded

#### Demonstrate a safe production change and an operational alert at Checkpoint 3

- **Goal.** Confirm the release and observability milestone
- **Approach.** Show the pipeline and health dashboard in the approved production environment. Record the instructor’s feedback and any required fixes.
- **Done when.** The client can inspect automatic promotion, rollback, health, and alerting

</details>

### The daily enrollment data path is prepared for the reporting checkpoint

17 Dec – 18 Dec · 7 h planned

- **Goal.** Start collecting repeatable job history ahead of Checkpoint 4
- **Approach.** Schedule a minimal incremental export within working hours and prepare the job definitions in source control.
- **Done when.** Daily raw exports can reach the Databricks workspace on schedule

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Schedule incremental enrollment exports to private S3 and Unity Catalog | 17 Dec | 17 Dec | 3.5 | Run one sample export through S3, Unity Catalog, and Databricks; Deploy LearnHub to AWS PROD with private stateful services |
| Define Databricks tables and a scheduled load from the staged enrollment data | 18 Dec | 18 Dec | 3 | Schedule incremental enrollment exports to private S3 and Unity Catalog |
| Record the second Week 3 AWS cost check before the weekend stop | 18 Dec | 18 Dec | 0.5 | Confirm pre-holiday AWS shutdown and record the midweek cost check |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Schedule incremental enrollment exports to private S3 and Unity Catalog

- **Goal.** Capture repeatable raw data during working hours
- **Approach.** Implement a date-based export, preserve unmodified raw records in S3, then send the same file to the Databricks volume. Schedule the job before server shutdown with scoped access and a Parameter Store token reference.
- **Done when**
  - The export is incremental and a run produces matching raw and volume files
  - The export role and token are scoped

#### Define Databricks tables and a scheduled load from the staged enrollment data

- **Goal.** Prepare automated processing and early run history
- **Approach.** Version the job definition, bronze, silver, and gold table contracts, date parameter, and rollout sequence. Set the load to run after upload within Free Edition capacity.
- **Done when**
  - Job and table definitions are in code
  - The schedule follows the upload and an initial load is recorded

#### Record the second Week 3 AWS cost check before the weekend stop

- **Goal.** Keep cost changes visible during delivery
- **Approach.** Record current spend, the comparison with the first check, and any unexpected usage while confirming the weekend shutdown.
- **Done when.** The second dated cost check and weekend stop are recorded

</details>

## Week 4 · Prove operational readiness and complete the client handover

21 Dec – 24 Dec · 38.33 h planned

- **Goal**
  - Show recoverability, security, reporting, and cost control
  - Freeze and present the release, then remove project AWS resources
- **Approach.** Finish recovery and data drills, publish operational documents, and complete the dated freeze and handover activities.
- **Done when**
  - Recovery, security, reporting, cost and operations meet the checkpoint criteria
  - Final tag, release declaration, and slides are submitted on schedule
  - Teardown, reflection, and time entries are complete

### LearnHub data can be restored and recovery results are measured

21 Dec – 23 Dec · 9.5 h planned

- **Goal.** Protect state and demonstrate recovery from failure
- **Approach.** Back up application stores, perform tested restores, and rehearse a controlled failure with timestamped measurements.
- **Done when.** Recovery time and observed data loss are recorded against defined targets

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Configure scheduled backups for application data and cluster recovery inputs | 21 Dec | 21 Dec | 3.5 | Deploy LearnHub to AWS PROD with private stateful services |
| Restore PostgreSQL and MongoDB and measure recovery time and data loss | 22 Dec | 22 Dec | 3.5 | Configure scheduled backups for application data and cluster recovery inputs |
| Rehearse a controlled broker or node failure and capture service recovery | 23 Dec | 23 Dec | 2.5 | Restore PostgreSQL and MongoDB and measure recovery time and data loss; Trigger a controlled service failure and verify alert delivery and recovery |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Configure scheduled backups for application data and cluster recovery inputs

- **Goal.** Protect the state required to restore LearnHub
- **Approach.** Back up PostgreSQL and MongoDB to approved private storage. Document the RabbitMQ configuration and durable message recovery boundary, persistent volumes, and K3s recovery inputs.
- **Done when**
  - A completed backup exists for both data stores
  - Broker and K3s recovery inputs and limits are documented

#### Restore PostgreSQL and MongoDB and measure recovery time and data loss

- **Goal**
  - Prove backups are usable
  - Measure observed recovery time and data loss
- **Approach.** Restore from backup in an isolated environment, verify schema and representative records, and compare the timestamps and counts with the expected point of recovery.
- **Done when**
  - Both restores pass application-level checks
  - Recovery time and data loss are recorded against agreed targets

#### Rehearse a controlled broker or node failure and capture service recovery

- **Goal.** Show application recovery under an operational failure
- **Approach.** Exercise an agreed failure scenario, observe the outage and queued work, recover the component, and verify LearnHub returns healthy and processes pending activity.
- **Done when**
  - The failure and recovery are visible with timestamps
  - Valid enrollment state and delayed event delivery are checked after recovery

</details>

### The client can open a daily enrollment and course completion report

21 Dec – 23 Dec · 8.5 h planned

- **Goal.** Publish a validated daily report with repeatable processing
- **Approach.** Build and schedule the Databricks layers, validate data, and demonstrate email failure alerts and replay from raw.
- **Done when.** The dashboard shows validated results, the same day can safely be rerun, and a failed run alerts the owner

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Implement daily enrollment and completion totals with privacy controls | 21 Dec | 21 Dec | 3 | Define Databricks tables and a scheduled load from the staged enrollment data |
| Publish the daily dashboard and verify the data-quality failure email | 22 Dec | 22 Dec | 2.5 | Implement daily enrollment and completion totals with privacy controls |
| Prove repeatable runs, date backfills, and a rebuild from retained raw data | 23 Dec | 23 Dec | 3 | Publish the daily dashboard and verify the data-quality failure email |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Implement daily enrollment and completion totals with privacy controls

- **Goal.** Build a trusted daily LMS dataset from the raw export
- **Approach.** Define the bronze, silver, and gold job stages for enrollments and completions. Apply types and business-key deduplication, then omit personal details from the reporting layers.
- **Done when**
  - Gold totals reconcile with valid source rows
  - Silver and gold exclude personal details and run under scoped access

#### Publish the daily dashboard and verify the data-quality failure email

- **Goal.** Show validated daily results and make invalid loads visible
- **Approach.** Build the dashboard from gold and add checks for expected input volumes, key uniqueness, required fields, values, and source totals. Induce a failed check and confirm alert delivery.
- **Done when**
  - The dashboard reflects the last validated run
  - An invalid run fails, preserves the published report, and sends a dated failure email

#### Prove repeatable runs, date backfills, and a rebuild from retained raw data

- **Goal.** Verify safe replay and recovery for the business report
- **Approach.** Rerun a date twice with the same expected output, backfill a previous date, then rebuild disposable silver and gold outputs from retained raw files.
- **Done when**
  - Repeat runs keep the same totals and no duplicate business keys
  - Backfill and rebuild results agree with expected source totals

</details>

### LearnHub access and AWS spending are checked against the project rules

21 Dec – 24 Dec · 3.5 h planned

- **Goal.** Verify least privilege, exposure, secret handling, and actual cost
- **Approach.** Inspect role permissions, network access and secret references, then compare actual spend with a monthly projection.
- **Done when.** Checks and remediation outcomes are documented, and cost calculations have a traceable basis

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Record the first Week 4 AWS cost check and investigate unusual spend | 21 Dec | 21 Dec | 1 | Audit AWS tags and record the second Week 2 cost check; Record the second Week 3 AWS cost check before the weekend stop |
| Audit secret handling, network exposure, and least-privilege access | 22 Dec | 22 Dec | 1 | Deploy LearnHub to AWS PROD with private stateful services; Schedule incremental enrollment exports to private S3 and Unity Catalog |
| Record the second cost check and publish the AWS Cost Report | 24 Dec | 24 Dec | 1.5 | Record the first Week 4 AWS cost check and investigate unusual spend; Audit secret handling, network exposure, and least-privilege access |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Record the first Week 4 AWS cost check and investigate unusual spend

- **Goal.** Track cost trends during the final week
- **Approach.** Review charges and look for unexpected resources, data transfer, or recurring storage costs. Compare the result with the earlier baseline.
- **Done when.** The first dated check lists observed charges and follow-up actions

#### Audit secret handling, network exposure, and least-privilege access

- **Goal.** Verify handbook security controls
- **Approach.** Inspect workload identities, secret references, private data services, allowed ingress, IAM boundaries, repository history checks, and the raw data export role. Record fixes or remaining findings.
- **Done when**
  - No sensitive material appears in code or images
  - Only approved access paths and scoped service permissions are enabled

#### Record the second cost check and publish the AWS Cost Report

- **Goal.** Show cost is measured and actively controlled
- **Approach.** Summarize actual and projected monthly spending, major cost drivers, stop schedule, retention assumptions, and any billing data lag.
- **Done when.** The Cost Report explains actual and forecast spending and includes two dated checks

</details>

### The instructor can review the operational documentation

23 Dec – 24 Dec · 8.33 h planned

- **Goal.** Complete the required operating and handover package
- **Approach.** Prepare the runbook, recovery documents, cost report, and final technical specification with decision records.
- **Done when.** The operating documents are ready before Checkpoint 4

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Write the Operations Runbook for deployments, alerts, and data job support | 23 Dec | 23 Dec | 2.5 | Configure scheduled backups for application data and cluster recovery inputs; Publish the daily dashboard and verify the data-quality failure email |
| Publish the Recovery Plan and Test Report with observed RTO and RPO | 24 Dec | 24 Dec | 1.5 | Restore PostgreSQL and MongoDB and measure recovery time and data loss; Rehearse a controlled broker or node failure and capture service recovery |
| Finalize the Technical Specification and consolidate architectural Decision Records | 24 Dec | 24 Dec | 1.83 | Audit secret handling, network exposure, and least-privilege access; Write the Operations Runbook for deployments, alerts, and data job support |
| Demonstrate operational readiness and confirm the Christmas shutdown | 24 Dec | 24 Dec | 1 | — |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Write the Operations Runbook for deployments, alerts, and data job support

- **Goal.** Give another operator enough information to run the system
- **Approach.** Document deployment and rollback, health and alert triage, daily schedule, and how to rerun, backfill, and troubleshoot a failed data job.
- **Done when.** A reviewer can find the operating steps, commands, owners, and escalation path

#### Publish the Recovery Plan and Test Report with observed RTO and RPO

- **Goal.** Make the recovery procedures and results traceable
- **Approach.** Document the backup scope, restore sequence, drill outcomes, and measured recovery time and data loss. Include recovery limitations and follow-up actions.
- **Done when.** The recovery plan explains how to restore backups and distinguishes recovery targets from measured outcomes

#### Finalize the Technical Specification and consolidate architectural Decision Records

- **Goal.** Hand over an accurate as-built technical record
- **Approach.** Update application, infrastructure, pipeline, monitoring, and data diagrams and decisions to reflect the deployed platform.
- **Done when.** The final specification and decision records describe the implemented design and its trade-offs

#### Demonstrate operational readiness and confirm the Christmas shutdown

- **Goal.** Close the readiness review and honor the holiday shutdown
- **Approach.** Show the restore, reporting, security, and operating procedures at the checkpoint. Record feedback and confirm the instance is stopped before Dec 25.
- **Done when.** Checkpoint feedback is recorded and the scheduled Dec 24 shutdown is verified

</details>

### The final release is frozen, presented, and cleaned up

24 Dec · 8.5 h planned

- **Goal.** Prepare the frozen release and submit the handover material. Record the reflection after delivery and cleanup.

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Apply the feature freeze and triage the remaining release fixes | 24 Dec | 24 Dec | 1 | Demonstrate operational readiness and confirm the Christmas shutdown |
| Rehearse the live release, alert, recovery, and teardown sequence | 24 Dec | 24 Dec | 2 | Apply the feature freeze and triage the remaining release fixes |
| Prepare the release declaration and the client presentation slides | 24 Dec | 24 Dec | 2 | Demonstrate operational readiness and confirm the Christmas shutdown |
| Tag the final release and submit the declaration and slides | 24 Dec | 24 Dec | 2.5 | Apply the feature freeze and triage the remaining release fixes; Rehearse the live release, alert, recovery, and teardown sequence; Prepare the release declaration and the client presentation slides |
| Publish the final reflection and review actual hours | 24 Dec | 24 Dec | 1 | Start AWS teardown live and verify that no billable resources remain |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Apply the feature freeze and triage the remaining release fixes

- **Goal.** Keep the final review focused on the agreed release scope
- **Approach.** Record the feature freeze and review remaining work against the permitted fixes, documentation, and cleanup categories.
- **Done when.** Feature freeze is recorded and any permitted fixes are identified

#### Rehearse the live release, alert, recovery, and teardown sequence

- **Goal.** Make the handover repeatable within the presentation slot
- **Approach.** Run through the 20-minute session, verify the presenter’s checklist, and review the owned AWS inventory and destroy plan for the live cleanup.
- **Done when.** The rehearsal covers the requested live scenarios and the cleanup plan targets project resources

#### Prepare the release declaration and the client presentation slides

- **Goal.** Prepare the final submission package
- **Approach.** Draft the production version list, measured service level, recovery results, cost, and known issues. Create a presentation with at most eight slides.
- **Done when.** The draft declaration matches the verified platform and the slide count is eight or fewer

#### Tag the final release and submit the declaration and slides

- **Goal.** Lock the handover release and deliver the handover documents
- **Approach.** Record the exact production digests and versions, verify the final release tag, and submit the declaration and slides by the final freeze.
- **Done when**
  - The tag identifies the reviewed release
  - The final declaration and slides are submitted by the confirmed final-freeze deadline

#### Publish the final reflection and review actual hours

- **Goal.** Complete the individual project handover
- **Approach.** Record what worked, what should change, and the hardest issue resolved. Record the actual time spent.
- **Done when.** The reflection is complete and hours reflect the actual work

</details>

## Week 5 · Project Handover and Resource Cleanup

24 Dec – 29 Dec · 4.5 h planned across tasks

### Project delivery to client on presentation day

24 Dec – 29 Dec · 4.5 h across the three activities

- **Goal.** Verify the frozen release, demonstrate the service and its recovery, and tear down owned AWS resources at the end of the assigned slot.
- **Done when.** The presentation and post-destroy inventory are complete. The Week 4 reflection uses the actual handover outcome.

| Task | Planned start | Planned due | Est. h | Depends on |
| --- | --- | --- | ---: | --- |
| Verify the frozen release and prepare the live handover environment | 24 Dec | 24 Dec | 1.5 | Tag the final release and submit the declaration and slides |
| Present LearnHub and demonstrate delivery, alerting, and recovery to the client | 24 Dec | 24 Dec | 1 | Verify the frozen release and prepare the live handover environment |
| Start AWS teardown live and verify that no billable resources remain | 29 Dec | 29 Dec | 2 | Present LearnHub and demonstrate delivery, alerting, and recovery to the client |

<details>
<summary>Task goals and acceptance criteria</summary>

#### Verify the frozen release and prepare the live handover environment

- **Goal.** Have the live platform ready before the presentation
- **Approach.** Start the approved environment before the slot, confirm health and demo credentials, and verify the release tag.
- **Done when.** The reviewed release is healthy and each demo entry point is available

#### Present LearnHub and demonstrate delivery, alerting, and recovery to the client

- **Goal.** Demonstrate the platform and explain its trade-offs
- **Approach.** Present service level, recovery results, and cost. Use the reviewed demonstration procedure and release artifacts prepared before the freeze, then answer the instructor’s questions.
- **Done when.** The application, a production change, alerting, and recovery are shown within the allocated session

#### Start AWS teardown live and verify that no billable resources remain

- **Goal.** Remove project AWS resources and prove cleanup
- **Approach.** Run the reviewed project-scoped destroy at the end of the presentation. Check the allocated region and account inventory for attributable resources and document any Cost Explorer lag.
- **Done when**
  - No owned billable resources remain after verification

</details>

## Checkpoint coverage

| Milestone | Reference date | Deliverable or requirement | Source |
| --- | --- | --- | --- |
| Kickoff | 1 Dec | Project selection and private GitHub access | Timeline |
| Checkpoint 1 | 4 Dec | Local application demo | Timeline |
| Checkpoint 1 | 4 Dec | BRD, WBS, Project Plan, and Technical Specification v1 | Timeline |
| Checkpoint 1 | 4 Dec | Databricks account and one completed data-path test | Data Engineering |
| Checkpoint 2 | 11 Dec | Must-have 1 · Local DEV and AWS PROD | Handbook |
| Checkpoint 2 | 11 Dec | Must-have 2 · Rebuild both environments from code | Handbook |
| Checkpoint 2 | 11 Dec | Must-have 3 · All services on Kubernetes | Handbook |
| Checkpoint 2 | 11 Dec | AWS instance, names, ownership, and tags | AWS |
| Checkpoint 3 | 18 Dec | Must-have 4 · Safe automatic release and rollback | Handbook |
| Checkpoint 3 | 18 Dec | Must-have 5 · Service health, alerting, and measured service level | Handbook |
| Checkpoint 4 | 24 Dec | Must-have 6 · Backup, restore, and failure recovery | Handbook |
| Checkpoint 4 | 24 Dec | Must-have 7 · Least privilege, secrets, and network exposure | Handbook |
| Checkpoint 4 | 24 Dec | Must-have 8 · Automated daily business reporting | Data Engineering |
| Checkpoint 4 | 24 Dec | Must-have 9 · Known and controlled AWS costs | AWS |
| Checkpoint 4 | 24 Dec | Must-have 10 · Operational handover documents | Timeline |

## Release and handover milestone references

The original workbook follows the **Project Deliverables and Timeline**, which places feature freeze on **28 December**, final freeze on **29 December**, and handover on **30 December**. The **Documentation Guideline** instead lists **24 December at 17:00** for the release declaration and slides and lists **28 or 29 December** as the presentation day for cleanup and reflection. Confirm the effective deadlines and assigned slot with the engineering lead. The dates below reproduce the workbook’s milestone references.

| Milestone | Reference date | Deliverable or requirement | Source |
| --- | --- | --- | --- |
| Feature freeze | 28 Dec | Restrict changes and prepare the handover | Timeline |
| Final freeze | 29 Dec | Tag release and submit declaration and slides | Timeline |
| Handover | 30 Dec | Present LearnHub and begin teardown live | Timeline |
