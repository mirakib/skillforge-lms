# ADR-0009 · Grafana Cloud for DEV and PROD monitoring

**18 December 2026 · Dashboard and alert rules published**

| Aspect | Summary |
| --- | --- |
| **Context** | One operator needs to compare DEV and PROD workload health, node capacity, API behavior, and logs. PROD has a single 4 GB node and stops outside scheduled hours. |
| **Options** | Run Prometheus, Loki, and Grafana on the clusters, use AWS-native monitoring for PROD and a separate DEV stack, or ship both clusters' signals to Grafana Cloud. |
| **Decision** | Use the Grafana Cloud Free stack with Alloy, Node Exporter, and kube-state-metrics on each cluster. Alloy forwards cluster-labeled metrics to Prometheus and structured logs to Loki. Argo deploys the collectors. A separate GitHub workflow publishes the dashboard, contact points, and alert rules. |
| **Access and routing** | Use separate DEV and PROD ingestion tokens and a separate Grafana publishing credential. Group operator views by cluster label. The PROD alert window follows scheduled working hours and holidays. Email routes cover workload failure and recovery and the configured backup events. |
| **Consequences** | The clusters run collectors and exporters while Grafana Cloud hosts storage, dashboards, and alert evaluation. Observability depends on outbound connectivity and the hosted stack. Verify the effective log retention against the seven-day requirement or record the reviewer's exception. |

**Evidence** · [Monitoring #660805](https://redmine.bjitgroup.com/issues/660805) · [DEV frontend alert drill #660806](https://redmine.bjitgroup.com/issues/660806) · [Dashboard publication run](https://github.com/mirakib/skillforge-lms/actions/runs/50233877787) · [Operator dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) · [Alert rules and setup](../monitoring.md)
