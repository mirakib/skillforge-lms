# LearnHub Business Requirements Document

**Version 2.0 · 18 December 2026 · Checkpoint 3 evidence update**

## 1. Document Control & Sign-Off Block

| Field | Value |
| --- | --- |
| Project | LearnHub, a self-paced Learning Management System |
| Engagement | BJIT Academy · DevOps & Cloud Engineering · YSD Batch 6 final project |
| Version | 2.0 |
| Author and delivery owner | Moshrekul Islam, trainee 30255 |
| Status | Draft for engineering lead review |
| Document date | 18 December 2026 |
| Revision history | 1.0 (7 Dec), Checkpoint 1 planning package. 2.0 (18 Dec), acceptance evidence and open verification after Checkpoint 3. |
| Submission | Checkpoint 1 planning package and Checkpoint 3 evidence update |
| Project record | [BRD task #659889](https://redmine.bjitgroup.com/issues/659889) · [Checkpoint 1 evidence task #659900](https://redmine.bjitgroup.com/issues/659900) |

| Approval role | Decision covered | Signature and date |
| --- | --- | --- |
| BJIT Academy engineering lead, acting as client representative | Approve scope, acceptance criteria, and any proposed targets adopted for the engagement | Pending. Record the approver, decision, and actual approval date in Redmine. |

## 2. Executive Summary & Business Case

- **Product.** LearnHub gives instructors one place to publish free, self-paced courses and gives students a way to enroll and track progress.
- **Business need.** The project baseline is a locally running application. The client needs a controlled production service, a safe way to release changes, and evidence that the service and its records can be recovered.

| Business objective | How the client will judge success |
| --- | --- |
| Deliver the core learning journey | An instructor publishes a course. A student registers, enrolls, completes its lessons, and receives the relevant in-app notifications. The instructor can see the enrollment and progress for their own course. |
| Lower the effort and risk of releases | One service update reaches production after tests, security checks, and client approval. A rollback exercise restores the previous version without a failed request in the agreed probe window. |
| Protect records and make service health visible | The operator receives an alert during a controlled failure. A restore drill records actual recovery time and data loss. |
| Give the client usable learning data | The client can open a validated daily report of enrollments and completions. Re-running a date gives the same totals without duplicate records. |
| Control cost and support handover | The cost report shows actual spend and an estimated monthly run rate. The operating documents let another engineer rebuild and support the platform. |

Expected return comes from reduced manual release and reporting effort, fewer repeated recovery steps, and avoided compute charges outside operating hours. Financial benefits will be evaluated against measured effort and spend as described in Section 8.

## 3. Project Scope & Boundaries

| Status | Scope |
| --- | --- |
| In scope · learning | Free web-based courses, student registration and sign-in, instructor course and lesson management, published catalog, enrollments, learner progress, course completion, instructor rosters, and in-app enrollment and completion notifications. Lessons can include text and links to externally hosted videos. |
| In scope · production readiness | Local DEV on a virtual machine and PROD on AWS. Rebuildable environments, required Kubernetes deployment, tested and approved releases, rollback, health visibility, alerts, backup and restore, least-privilege access, and cost control. |
| In scope · reporting and handover | A one-time data-path test for Checkpoint 1, followed by a validated daily enrollment and completion report, failure alerts, safe replay, retained raw data, operational documentation, and teardown evidence. |
| Out of scope · Won’t deliver in this engagement | Paid courses, payments, quizzes, certificates, live classes, course file uploads, and hosted video. Learner email delivery is outside scope. Operational email alerts for failed reporting runs are in scope. |
| Target users and region | Students and course instructors use LearnHub. The client representative reviews the report and the operator supports the service. **[ASSUMPTION]** Initial use is an English-language pilot in Bangladesh. AWS Singapore (`ap-southeast-1`) is the selected hosting region. |
| Time and spending constraints | Use only the assigned AWS account, region, and resource allowance. The engagement uses one approved production server, scheduled workday operation, and Databricks Free Edition for reporting. Paid third-party subscriptions, domains, and certificates are outside the approved spend. The project-funded AWS environment is removed at handover. |

| Checkpoint | Planned date in 2026 | Required evidence |
| --- | --- | --- |
| 1 · Plan approved | 4 Dec | Local LearnHub demonstration, BRD, WBS, Project Plan, Technical Specification v1, Redmine work hierarchy, and a one-time Databricks data-path test. |
| 2 · Platform live | 11 Dec | Working DEV and PROD built from code, all application services running in containers on Kubernetes, and compliant AWS resource names and tags. |
| 3 · Safe releases and visible health | 18 Dec | Approved release of one service, rollback under a continuous probe, health coverage, a delivered alert, and a measured service-level result. |
| 4 · Ready for handover | 24 Dec | Restore and failure drills, access and exposure checks, daily reporting and replay evidence, cost report, and operating and recovery documents. |
| Freeze and handover | 24 Dec | Feature freeze on 24 Dec, final release declaration and slides on 24 Dec, and live handover with AWS cleanup verification on 30 Dec. |

## 4. Stakeholder Matrix (RACI)

| Activity | Engineering lead and client representative | DevOps engineer | Course instructor | Student | Handover operator role |
| --- | --- | --- | --- | --- | --- |
| Approve scope, targets, and checkpoint outcomes | A | R | C | I | C |
| Validate course publishing, enrollment, and progress workflows | A | R | C | C | I |
| Deliver and operate DEV and PROD, monitor health, and test recovery | I | A/R | I | I | C |
| Approve PROD promotion and verify release evidence | A | R | I | I | C |
| Review daily learning reports and failure notifications | A | R | C | I | C |
| Review operating documents and demonstrate handover | A | R | I | I | C |

The engineer owns delivery during the engagement. **[ASSUMPTION]** The handover operator is a role for the guidance and rehearsal. The client will designate a person if operations continue.

## 5. Current State ("As-Is") vs. Future State ("To-Be")

| Area | As-is at BRD preparation | To-be at acceptance |
| --- | --- | --- |
| Learning journey | The local application supports course publishing, student enrollment, progress tracking, and in-app notifications. The local workflow demonstration is marked resolved in Redmine. | Learners and instructors can complete the same agreed workflow on the approved production service during its operating window. [Local demo task](https://redmine.bjitgroup.com/issues/659887) |
| Hosting and change | The local application is the evidenced baseline for this BRD. DEV/PROD rebuild, controlled release, and rollback are checkpoint acceptance items. | The engineer can rebuild both environments and show an approved, tested production change plus rollback evidence. |
| Visibility and recovery | Availability, alert delivery, and measured recovery outcomes are pending their checkpoint demonstrations. | The client can see health and availability, receive an actionable alert, and review a proven restore with measured recovery time and data loss. |
| Learning analytics | The one-time path succeeded on 7 Dec 2026. It verified one enrollment and one completion from the application’s 4 Dec UTC data. | A scheduled, validated report is available on operating days. The client can rebuild a prior date and verify unchanged totals. [Verified sample task](https://redmine.bjitgroup.com/issues/659898) |

## 6. Core Business Requirements

All rows are **Must** in MoSCoW because they preserve the minimum LearnHub workflow or satisfy a mandatory client outcome. Section 3 records the Won’t scope. “Handbook” in the acceptance column refers to the numbered client must-haves.

| Req ID | Business Area | Requirement Description | Priority | Acceptance Criteria / Success Metric |
| --- | --- | --- | --- | --- |
| BR-01 | Accounts and roles | The system must allow students to register and sign in and restrict teaching functions to approved instructor accounts. | Must | Register and sign in as a student. Sign in with an assigned instructor account. A student is denied instructor publishing access. |
| BR-02 | Course creation and publishing | The system must let instructors maintain their own courses, add text lessons with optional external video links, and publish a course with at least one lesson. | Must | A draft is absent from the public catalog. Publishing an empty draft fails. The published course appears after a lesson is added and the instructor publishes it. |
| BR-03 | Discovery and enrollment | The system must show published courses and allow a signed-in student to enroll once per course and open the enrolled lesson content. | Must | Repeat enrollment for the same student and course returns the existing enrollment. An unpublished course cannot be enrolled in. An unenrolled user cannot open the protected learning view. |
| BR-04 | Progress and instructor oversight | The system must record lesson completion, show student progress, and let instructors view the roster and progress of students in courses they own. | Must | Completing every lesson gives 100% progress and a completion timestamp. Repeating a completion leaves progress unchanged. The course owner can see the roster. Another instructor is denied. |
| BR-05 | Learner notifications | The system must show in-app enrollment and completion notifications and let students mark them as read. Enrollment and progress must continue during a notification outage. | Must | A test student receives one notice for each event and can mark it as read. An enrollment created while notifications are unavailable remains valid and the notice appears once after recovery. |
| BR-06 | Rebuildable DEV and PROD | The system must run in an isolated DEV on a local virtual machine and in PROD on assigned AWS resources. Both environments must be rebuildable from versioned code and run all application services in containers on Kubernetes. | Must | A clean rebuild from the documented inputs reaches a working application in both environments. The learner journey works and workload inventory covers the web application and four business services in each environment. **Checkpoint 2. Handbook 1–3.** |
| BR-07 | Safe release and rollback | The system must promote a tested and security-checked build of a single changed service from DEV to PROD automatically after client approval and support rollback without downtime. | Must | Evidence shows passing checks, approval, the same build identity in DEV and PROD, and a controlled rollback to the prior version with zero failed requests during the agreed probe window. **Checkpoint 3. Handbook 4.** |
| BR-08 | Health, alerting, and service level | The system must make the health of every service visible, notify the operator about failures, and report performance against an agreed service level. | Must | The reviewer sees health for every application service and each critical dependency. A controlled failure produces a delivered alert identifying the service and time. Evidence shows the agreed target, observation window, and measured result. **Checkpoint 3. Handbook 5.** |
| BR-09 | Backup and recovery | The system must protect critical LearnHub records with backups and demonstrate restoration and recovery after representative failures. | Must | Prove restore of the relational and document data stores in an isolated environment. Validate representative records, rehearse a controlled failure, and record measured recovery time and data loss against approved targets. **Checkpoint 4. Handbook 6.** |
| BR-10 | Security and privacy | The system must restrict each user, service, and operator to the access it needs, protect secrets, and keep private data and services out of public access. | Must | Access checks confirm data and service isolation. Repository and release evidence show secrets excluded from code and images. Reports contain aggregates without learner names, emails, or phone numbers. **Checkpoint 4. Handbook 7.** |
| BR-11 | Scheduled business data and reporting | The system must automatically collect new or changed enrollment records on operating days and publish a client-readable daily report of enrollments and course completions. | Must | Scheduled history shows collection before shutdown and processing after receipt. The client can open daily counts. A day with no records has a recorded explanation. **[ASSUMPTION]** The report also breaks totals down by course. **Checkpoint 4. Handbook 8.** |
| BR-12 | Data quality and failure alerts | The system must validate data before publishing report results and email the responsible recipient when processing or a quality check fails. | Must | Verify required values, unique business keys, valid event data, and totals against the source. An induced invalid load leaves the last validated report available and sends an email with the date, failed step, and reason. **Checkpoint 4. Handbook 8.** |
| BR-13 | Raw retention and safe replay | The system must retain original dated extracts and support retry, backfill, and report rebuild without duplicate results. | Must | Run one date twice, backfill a prior date, and rebuild the reporting output from the retained raw data. Counts agree with the expected source totals and keys remain unique. **Checkpoint 4. Handbook 8.** |
| BR-14 | Cost visibility and control | The system must support identifying LearnHub charges, managing resource use within the assigned allowance, and estimating monthly spend. | Must | Two dated cost reviews per week, compliant project ownership tags, actual and projected cost with key drivers, and evidence of scheduled stop and healthy restart are available. **Checkpoint 4. Handbook 9.** |
| BR-15 | Handover and operational evidence | The system must be supported by clear, traceable instructions so another engineer can operate, recover, and rebuild LearnHub. | Must | The reviewer can follow the Operations Runbook, Recovery Plan and Test Report, Cost Report, final Technical Specification, and decision records. Redmine links the evidence. The final handover records release results and AWS cleanup. **Checkpoint 4 and handover. Handbook 10 and Section 8.** |

### Checkpoint 3 evidence status

| Requirement | Review evidence | Follow-up |
| --- | --- | --- |
| **BR-07 · Safe release and rollback** | A security-held release received an owner decision. DEV and PROD were verified after promotion. A separate comparison captured all eight matching digests. The DEV courses rollback returned HTTP 200 on all 1,331 observed catalog checks. [Checkpoint 3 Evidence](https://redmine.bjitgroup.com/projects/ysd_b6_devops_final_project_trainee_30255/wiki/Checkpoint_3_Evidence) | Record reviewer acceptance against the approval requirement. |
| **BR-08 · Health, alerting and service level** | The Grafana dashboard and rules were published. The frontend failure and recovery drill covers operational alerting. [Dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) · [Alert drill #660806](https://redmine.bjitgroup.com/issues/660806) | Verify the delivered notification and the full-window external PROD result against the proposed 99.0% target. [SLI #660808](https://redmine.bjitgroup.com/issues/660808) |
| **BR-09 · Backup and recovery** | The PROD backup capture includes a dated S3 manifest, three PostgreSQL dumps and one MongoDB archive. [Backup #660834](https://redmine.bjitgroup.com/issues/660834) | Complete an isolated restore and measure RTO and RPO. |
| **BR-11–BR-13 · Reporting and replay** | The one-time private S3 and Databricks sample established the route. [Sample #659898](https://redmine.bjitgroup.com/issues/659898) | Verify scheduled incremental export, downstream processing and replay. [Export #660827](https://redmine.bjitgroup.com/issues/660827) · [Load #660829](https://redmine.bjitgroup.com/issues/660829) |
| **BR-14 · Cost control** | The 18 December review recorded project-tagged spend and compared observed runtime with the schedule. [Cost check #660831](https://redmine.bjitgroup.com/issues/660831) | Refresh the estimate and confirm final spend at teardown. |

## 7. Non-Functional & Enterprise Compliance Requirements

| ID | Area | Requirement and verification |
| --- | --- | --- |
| NFR-01 | Security and data protection | Use least-privilege access, keep raw extracts and backups private, and exclude personal details from reports. Verify access rules and secret handling under BR-10. **[ASSUMPTION]** Verify encryption for application data at rest and over public or untrusted connections. |
| NFR-02 | Availability and service commitment | **[ASSUMPTION]** Target at least **99.0%** successful learner availability probes during approved operating hours. Measure a representative learner action over the agreed observation window. Record planned shutdowns outside the service window and count failed checks within it. Agree the objective at Checkpoint 3 before treating it as an acceptance target. |
| NFR-03 | Performance and capacity | **[ASSUMPTION]** The 95th percentile response time should be **2 seconds or less** for catalog and progress actions at **10 concurrent pilot users**, measured on client-controlled LearnHub responses. Record the tested workload and review capacity if demand exceeds it. |
| NFR-04 | Recovery and data loss | **[ASSUMPTION]** Initial recovery targets are **RTO ≤ 60 minutes** and **RPO ≤ 24 hours** for backed-up application records. Confirm backup frequency and how extended planned shutdowns affect the target. Measure both in a restore drill and document coverage limits. |
| NFR-05 | Localization and operating time | **[ASSUMPTION]** English is the first-release interface language. Use the agreed Bangladesh operating time for human schedules and keep exported event timestamps in UTC. Label the reporting day’s time zone and test a record near the day boundary. |
| NFR-06 | Accessibility | **[ASSUMPTION]** Use WCAG 2.2 AA as the proposed review target for core web journeys. Check keyboard navigation, focus, form labels, contrast, and responsive reflow. Record results, gaps, and the accessibility of external lesson media before making a conformance claim. [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) |
| NFR-07 | Governance and auditability | Apply the BJIT Academy project controls for ownership, evidence, review, and retention. Keep production logs for the required seven days and record acceptance evidence in private Redmine issues. Statutory or certification obligations are subject to client confirmation if the pilot extends to real users. |

## 8. Financial Impact & Success Metrics

| Cost or benefit | Measurement approach |
| --- | --- |
| Direct operating cost | Record actual charges for compute, storage, backups, and transfer. Estimate the monthly run rate using the approved operating schedule and recurring costs that continue when the server is stopped. Record billing data lag and compare against the assigned allowance. |
| Release and reporting effort | Record hands-on time for a representative release and report cycle, then measure the same activities after automation. Estimate time savings using measured minutes per occurrence and observed frequency. |
| Recovery exposure | Use drill results to show how long the service can be unavailable and how much data may be lost. Capture the operational effect before assigning a financial value. |
| Investment and return | Track delivery and training effort separately from ongoing cloud spend. Calculate financial return only after a verified baseline, approved labor rate, and observed costs are available. |


| KPI | Measurement | Proposed at 6 months | Proposed at 12 months |
| --- | --- | --- | --- |
| Learner service availability | Successful learner probes divided by eligible probes in approved operating hours | At least 99.0% | At least 99.5% |
| On-time report delivery | Operating days with a validated report by the agreed cutoff divided by scheduled reporting days | At least 95% | At least 98% |
| Manual release and report effort | Combined hands-on time per month, compared with the pilot baseline | 20% lower | 35% lower |
| Learning completion | Share of a cohort’s enrollments completed within 30 days | 5 percentage points above baseline | 10 percentage points above baseline |
| Cost compliance | Monthly actual cloud spend compared with the approved allowance | Within allowance in every measured month | Within allowance in every measured month |

## 9. Dependencies, Risks & Change Management

| Dependency | Business effect |
| --- | --- |
| Assigned AWS access and resource allowance | Production hosting, backup retention, and billing evidence depend on access to approved resources. |
| LearnHub enrollment and completion records | Reports depend on an accessible source, agreed day boundaries, and sufficient representative activity. |
| Databricks Free Edition and the reporting recipient | Daily processing and evidence depend on available workspace capacity and an authorized recipient who can receive and act on failure emails. |
| External lesson-video providers | Learners depend on instructors choosing usable and accessible links. Link checks form part of course review. |
| Private repository, Redmine, and engineering lead availability | Checkpoint approval and release traceability depend on accessible evidence and timely decisions. |

| Risk | Impact | Likelihood | Mitigation |
| --- | --- | --- | --- |
| Assigned cloud permissions or quotas delay deployment | A checkpoint demonstration or required evidence slips. | Medium | Verify access early. Escalate blocked actions with the exact error and record a revised due date and evidence plan in Redmine. |
| A single production server fails during service hours | Learners cannot access courses and progress updates stop. | Medium | Verify scheduled restart, run a controlled recovery drill, and keep retrievable backups and clear recovery steps. |
| The daily extract misses shutdown or Free Edition capacity | The report is late or retains the prior validated result. | Medium | Schedule export during operating hours, run processing after upload, retain raw data, and rehearse alerting and replay. |
| A report discloses learner details or duplicate results | Privacy is compromised or the client loses trust in the totals. | Medium | Review source fields, publish aggregate data, reconcile with source counts, and test same-day replay before release. |
| Scope expands into new product features | Production readiness and acceptance work lose time. | Medium | Baseline scope with the engineering lead and assess new requests in Redmine for impact before approving a change. |
| Knowledge depends on one delivery engineer | The client has difficulty operating or recovering LearnHub after handover. | High | Keep the runbook current and rehearse release, alert handling, restore, report replay, and handover using the documented steps. |

| Organizational change activity | Audience and proof |
| --- | --- |
| Orient instructors and students | Walk through publishing, finding a course, enrolling, finding notifications, and tracking lesson completion. Record questions or gaps. |
| Train the reviewer and operator | Demonstrate reading the daily report, triaging a failed report, safe replay, backup recovery, and escalation. Provide a short runbook and walkthrough checklist. |
| Control changes and approvals | Record scope or target changes, impact, approval, effective date, and revised acceptance criteria in Redmine. Keep late evidence tied to the actual completion date. |
| Complete handover | Verify operating documents and release evidence with the engineering lead, then record the handover decision and AWS cleanup proof. |


## 10. Glossary of Terms

| Term | Meaning |
| --- | --- |
| AWS | Amazon Web Services, the assigned hosting platform for PROD. |
| BRD | Business Requirements Document. Defines scope, business outcomes, and their acceptance criteria. |
| DEV / PROD | Test and production environments, respectively. |
| Enrollment | One student’s record of joining one published course. |
| Course completion | The point at which a student has marked all lessons in an enrollment as complete. |
| KPI | Key Performance Indicator. A measure used to assess progress toward a business outcome. |
| MoSCoW | Priority labels Must, Should, Could, and Won’t deliver in the current scope. |
| RACI | Responsible, Accountable, Consulted, and Informed. R performs the work, A owns the decision, C provides input, and I receives updates. |
| Raw data / backfill | An original dated extract and the processing of a previously missed or selected reporting date. |
| RTO / RPO | Recovery Time Objective is the target time to restore service. Recovery Point Objective is the maximum target amount of recent data, measured in time, that may be lost. |
| SLI / SLO / SLA | An indicator is a measured service result. An objective is its target. An agreement is a formal service commitment. |
| WCAG | Web Content Accessibility Guidelines. |
| WBS | Work Breakdown Structure. The decomposition of delivery work into planned deliverables and tasks. |
