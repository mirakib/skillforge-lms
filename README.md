# LearnHub

LearnHub is a self-paced learning management system where instructors publish courses and students work through them at their own pace.

## What you can do

- **Students** can browse the course catalog, enroll in published courses, complete lessons, track their progress, and receive in-app notifications when they enroll or finish a course.
- **Instructors** can build courses with written lessons and external video links, publish them to the catalog, and view enrollment rosters and learner progress.

## Architecture

Nginx serves the React application and routes browser requests to four independently built backend services. Each backend owns its data. Users, Courses, and Enrollments each use a separate database on a shared PostgreSQL server. Notifications stores the inbox in MongoDB.

![LearnHub multiservice architecture showing the browser, Nginx, four backend services, PostgreSQL, MongoDB, and RabbitMQ](docs/diagrams/multi-service-architecture.svg)

| Component | Technology | Responsibility |
| --- | --- | --- |
| Frontend | React, Vite, Nginx | Student and instructor interfaces and API routing |
| Users | Python, FastAPI, PostgreSQL | Registration, sign-in, and profiles |
| Courses | Python, FastAPI, PostgreSQL | Course catalog, lesson management, and publishing |
| Enrollments | Python, FastAPI, PostgreSQL | Enrollments, lesson progress, and instructor rosters |
| Notifications | Node.js, Express, MongoDB | In-app inbox and notification read status |

## How enrollment works

When a student enrolls or completes a course, the Enrollments service saves the change and a corresponding event in the same database transaction. A background worker publishes the event to RabbitMQ. The Notifications service stores it by event ID so a retry leaves a single inbox entry. The student’s request can complete while the notification is still being delivered.

![Sequence diagram showing the enrollment request, database transaction, and asynchronous RabbitMQ notification delivery](docs/diagrams/sequence%20diagram.svg)

## How it runs

**Docker Compose** runs the full stack locally and serves the frontend at `http://localhost:8080` by default. Each application image is built from a Docker Hardened Image (DHI) base, and the database and broker containers also use DHI. Optional demo data includes instructor and student accounts and eleven published courses.

**Helm on K3s** uses one chart with separate values for local DEV and the planned single-node AWS PROD deployment. From DEV, run `bash infra/dev/deploy.sh` to install or upgrade LearnHub and print its Traefik URL. The chart defines internal Services, persistent storage, and resource limits sized for the 4 GiB node. [Deployment guide](docs/deployment.md)

