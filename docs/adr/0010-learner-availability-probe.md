# ADR-0010 · Measure learner availability at PROD ingress

**18 December 2026 · Revised 24 December 2026 · Measurement procedure in use**

| Aspect | Summary |
| --- | --- |
| **Context** | A healthy pod can still be unreachable from a learner's network. The project needs a reproducible result for an entire operating window. |
| **Options** | Count Ready pods, use health probes inside the cluster, or measure a representative learner operation from outside the cluster. |
| **Decision** | Probe the public PROD `GET /api/courses/catalog` route once per scheduled minute on an agreed workday, from 09:00 to 17:00 Asia/Dhaka. A passing sample returns HTTP 200 and a valid JSON array within five seconds. Compute the rate over all 480 scheduled slots, including failures and missed samples in the denominator. |
| **Target** | Use 99.0% as the documented objective and record reviewer agreement, the measurement date, and the raw result in Redmine. |
| **Consequences** | The check covers public ingress, the Courses API, and its database read. Use separate checks for authenticated actions and recovery. Record the current public origin and run the collector from an allowed external network for the full window. |

**Evidence boundary.** The in-cluster Alloy probe is a 60-second health and alerting signal. The controlled PROD rollback recorded 461 public catalog requests and zero failures over its drill interval. That provides rollback evidence. The workspace did not contain a scored external series covering all 480 eligible slots for the service-level result. Record a sampled interval with its actual duration, good/failed/missing counts, and vantage point.

**Evidence** · [Measurement procedure and signal inventory](../service-level-target-and-signals.md#learner-availability) · [Definition task #660800](https://redmine.bjitgroup.com/issues/660800) · [Measurement task #660808](https://redmine.bjitgroup.com/issues/660808)
