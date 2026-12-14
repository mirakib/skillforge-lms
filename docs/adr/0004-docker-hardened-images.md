# ADR-0004 · Docker Hardened Images

**14 December 2026 · Implemented in the application builds**

| Aspect | Summary |
| --- | --- |
| **Decision** | Build the LearnHub application images from Docker Hardened Images. Use Python 3.13 for Users, Courses and Enrollments, Node.js 24 for Notifications and the frontend build, and Nginx 1.30 for the frontend runtime. Use separate build and runtime stages and run the five application containers as UID `65532`. |
| **Rationale** | Smaller runtime images and an unprivileged process reduce the packages and privileges available inside an application container. Separate build stages keep compilers and development tools out of the shipped runtime layers. |
| **Alternative** | Standard upstream Python, Node.js and Nginx images would provide a familiar build and debugging environment. The project would own the runtime package and privilege restrictions. |
| **Trade-offs** | Building from DHI depends on registry access. The GitHub job authenticates to `dhi.io` for builds and backing images, checks release candidates, and publishes to private ECR. Image scanning is available on request. The release manifest records the published digests for reproducible DEV and PROD deployment. |

**Traceability** · [Image build task #660772](https://redmine.bjitgroup.com/issues/660772) · [Users Dockerfile](../../services/users/Dockerfile) · [Notifications Dockerfile](../../services/notifications/Dockerfile) · [Frontend Dockerfile](../../services/frontend/Dockerfile) · [Release workflow](../../.github/workflows/pipeline.yml)
