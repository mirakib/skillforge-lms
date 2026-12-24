# ADR-0009 · Grafana Cloud for DEV and PROD monitoring

**18 December 2026 · Revised 24 December 2026 · Collectors and cloud publishing verified**

| Aspect | Summary |
| --- | --- |
| **Context** | One operator needs to compare DEV and PROD workload health, node capacity, API behavior, and logs. PROD has a single 4 GB node and stops outside scheduled hours. |
| **Options** | Run Prometheus, Loki, and Grafana on the clusters, use AWS-native monitoring for PROD and a separate DEV stack, or ship both clusters' signals to Grafana Cloud. |
| **Decision** | Use the Grafana Cloud Free stack with Alloy, Node Exporter, and kube-state-metrics on each cluster. Alloy forwards cluster-labeled metrics to Prometheus and structured logs to Loki. Separate pinned Argo monitoring applications deploy the collectors to each cluster. A manually dispatched GitHub workflow publishes the operator and uptime dashboards, contact points, and alert rules from `main`. |
| **Access and routing** | Use separate stack ingestion tokens under `allo-dev` and `alloy-prod` with `metrics:write` and `logs:write`. Store each in its own cluster. The Grafana publishing workflow uses a separate Editor service-account token. Group operator views by cluster label. The PROD alert window follows scheduled working hours and holidays. Email routes cover workload failure and recovery, backup lifecycle events, and export failure. PROD Alloy reads Kubernetes job events, with a legacy host-log reader retained for the prior format. |
| **Consequences** | The clusters run collectors and exporters while Grafana Cloud hosts storage, dashboards, and alert evaluation. Observability depends on outbound connectivity and the hosted stack. Verify the effective log retention against the seven-day requirement or record the reviewer's exception. |

**Evidence** · [Monitoring #660805](https://redmine.bjitgroup.com/issues/660805) · [DEV frontend alert drill #660806](https://redmine.bjitgroup.com/issues/660806) · [Two dashboards and 32 rules published](https://github.com/mirakib/skillforge-lms/actions/runs/51328560267) · [Operator dashboard](https://goldcobra3340.grafana.net/d/learnhub-operator) · [Alert rules and setup](../monitoring.md)
