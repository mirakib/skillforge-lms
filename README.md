# LearnHub

LearnHub is a self-paced learning management system. Instructors create and publish courses with text lessons and external video links. Students enroll, track progress, and receive in-app notifications.

## Run locally

Use Docker Engine or Docker Desktop with Linux containers and Docker Compose 2.24.4 or later. Copy `.env.example` to `.env` and set a different random value for every required secret. Use a JWT secret of at least 32 bytes. Set `DEMO_PASSWORD` to a password of 10–128 characters if you want demo courses and accounts.

On a fresh checkout, this PowerShell snippet generates the local configuration and enables demo data.

```powershell
if (Test-Path .env) { throw "An .env file already exists." }
Get-Content .env.example | ForEach-Object {
    if ($_ -match '^([A-Z_]+)=$') {
        $bytes = New-Object byte[] 24
        $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
        try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
        "$($Matches[1])=$([BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant())"
    } else { $_ }
} | Set-Content -Encoding ascii .env
```

```sh
docker login dhi.io
docker compose up --build -d --wait
docker compose ps -a
```

Open [http://localhost:8080](http://localhost:8080). The Compose stack uses Docker Hardened Images for its build stages and infrastructure services. The `learnhub-dhi` project creates its own local volumes.

On a Windows host where Docker is installed in Ubuntu WSL, run the Docker commands from Ubuntu or prefix them with `wsl --exec` from PowerShell.

## Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Instructor | `instructor@learnhub.example.com` | Value of `DEMO_PASSWORD` at first seed |
| Student | `student@learnhub.example.com` | Value of `DEMO_PASSWORD` at first seed |

The demo seed includes eleven published courses across technology, design, data, and business. The instructor account is provisioned with demo data. Register in the browser to create additional student accounts.

## Project guide

- [Demo walkthrough](docs/demo.md)
- [Local deployment, operations and smoke tests](docs/deployment.md)
- [Service architecture and design decisions](docs/architecture.md)
- [Week 1 plan and handbook compliance matrix](TASKS.md)
