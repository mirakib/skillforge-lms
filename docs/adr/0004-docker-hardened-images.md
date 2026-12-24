# ADR-0004 · Docker Hardened Images

**14 December 2026 · Revised 24 December 2026 · Implemented**

| Aspect | Summary |
| --- | --- |
| **Decision** | Build the LearnHub application images from Docker Hardened Images. Use Python 3.13 for Users, Courses and Enrollments, Node.js 24 for Notifications and the frontend build, and Nginx 1.30 for the frontend runtime. Use separate build and runtime stages and run the five application containers as UID `65532`. |
| **Rationale** | Smaller runtime images and an unprivileged process reduce the packages and privileges available inside an application container. Separate build stages keep compilers and development tools out of the shipped runtime layers. |
| **Alternative** | Standard upstream Python, Node.js and Nginx images would provide a familiar build and debugging environment. The project would own the runtime package and privilege restrictions. |
| **Trade-offs** | Building from DHI depends on registry access. The GitHub job authenticates to `dhi.io` for builds and backing images, checks release candidates, and publishes to private ECR. The manual release scans images by default. The release manifest records the published digests for reproducible DEV and PROD deployment. |

**PostgreSQL exception (v0.9.3).** The Debian DHI PostgreSQL release retained a critical `libxml2` finding. The adopted PostgreSQL 17.12 image uses a Debian 13 runtime and a PostgreSQL build with optional XML support disabled, preserving the PostgreSQL major version and existing data directory. An Alpine migration would have required a separate data migration and compatibility plan. LearnHub owns rebuilds, patch tracking, scan evidence, and volume compatibility tests for the custom image. This decision applies to PostgreSQL; the application Dockerfiles continue to use DHI. [PostgreSQL Dockerfile](../../infra/postgres/Dockerfile) · [Image compatibility and build PR](https://github.com/mirakib/skillforge-lms/pull/46)

**Traceability** · [Image build task #660772](https://redmine.bjitgroup.com/issues/660772) · [Users Dockerfile](../../services/users/Dockerfile) · [Notifications Dockerfile](../../services/notifications/Dockerfile) · [Frontend Dockerfile](../../services/frontend/Dockerfile) · [Release workflow](../../.github/workflows/pipeline.yml)
