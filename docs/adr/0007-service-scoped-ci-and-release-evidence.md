# ADR-0007 · Service-scoped CI and verified ECR releases

**18 December 2026 · Revised 24 December 2026 · Implemented**

| Aspect | Summary |
| --- | --- |
| **Context** | LearnHub ships five application images and three backing-service images. A change to one service should still produce a complete release that DEV and PROD can reproduce. |
| **Options** | Rebuild every image on every run, maintain independent release pipelines per service, or use one pipeline to select changed services and assemble the complete image set. |
| **Decision** | Use one entry workflow with reusable service, security, container, release, and deployment workflows. Select affected service checks and builds from the source diff. Reuse verified ECR digests for unchanged images and republish missing images when needed. |
| **Release identity** | Tag published images with the source commit. Only an owner-initiated manual run on `main` requests a release version, using an unused `vMAJOR.MINOR.PATCH`. Verify all eight ECR digests before creating the Git tag and publishing the manifest and CycloneDX SBOMs. Generate Trivy SBOMs for new builds and obtain SBOMs for reused images as required by the release workflow. Pushes and pull requests run CI without creating a release. |
| **Security decision** | Dependency, source, secret, and container scans default to enabled on manual runs. Findings that meet the configured threshold hold candidate publication. The repository owner records `proceed` or `abort` with the held run ID and a reason. |
| **Consequences** | Routine checks can skip unaffected services while deployment still consumes a complete release. A security review can require a second run. Digest records and SBOMs establish traceability for the selected image set. The workflow summary reports release identity, image digests, findings and deployment outcomes. Historical numbered release names in the Week 3 runs describe the earlier workflow. |

**Evidence** · [Service-scoped CI #660796](https://redmine.bjitgroup.com/issues/660796) · [Release evidence #660797](https://redmine.bjitgroup.com/issues/660797) · [Held run](https://github.com/mirakib/skillforge-lms/actions/runs/49977990241) · [Decision and rollout](https://github.com/mirakib/skillforge-lms/actions/runs/49979847606) · [Pipeline](../../.github/workflows/pipeline.yml) · [Operator instructions](../argo-deployment.md#review-a-security-hold)
