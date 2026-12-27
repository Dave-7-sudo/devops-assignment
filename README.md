# DevOps Demo API

A small FastAPI application used to demonstrate tests, Docker builds, GHCR
publishing, SSH staging deployment, and deployment health verification.

## Technology stack

- Python 3.12
- FastAPI
- Uvicorn
- Pytest and HTTPX
- Docker
- GitHub Actions
- GitHub Container Registry (GHCR)
- Linux staging host accessed by SSH

No extra application framework or database is needed for this assignment.

## Project structure

```text
devops-internship-assignment/
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   └── test_main.py
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── scripts/
│   └── deploy.sh
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── README.md
└── SECURITY.md
```

## Prerequisites

Local:

- Python 3.12
- Docker Engine/Desktop
- PowerShell or a POSIX shell

GitHub/staging:

- Repository Actions enabled
- A Linux staging server with Docker, Bash, curl, and SSH access
- A deployment SSH key registered on the server
- GHCR read credentials on the staging server
- GitHub encrypted repository or environment secrets described below
- Network access to the staging health URL

## Local installation

From the project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

POSIX equivalent:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Run locally

```bash
export APP_ENVIRONMENT=development
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

PowerShell:

```powershell
$env:APP_ENVIRONMENT="development"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Endpoints:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/info`

## Run tests locally

```bash
python -m pytest -v
```

Verified in this workspace: 3 tests passed.

## Docker

Build and run:

```bash
docker build -t devops-demo-api:local .
docker run --rm -d --name devops-demo-api -p 8000:8000 devops-demo-api:local
curl --fail http://127.0.0.1:8000/health
```

PowerShell health verification:

```powershell
curl.exe --fail http://127.0.0.1:8000/health
```

Inspect runtime identity:

```bash
docker exec devops-demo-api id
```

Stop it:

```bash
docker rm -f devops-demo-api
```

The final image runs as the dedicated `appuser` account. Container build and
non-root runtime identity were verified locally; the exact remediated health
check was verified on host port 8001 in this workspace.

## CI/CD pipeline

[ci-cd.yml](.github/workflows/ci-cd.yml) runs on pushes and pull requests
targeting `main`.

1. Checkout source.
2. Set up Python 3.12.
3. Install `requirements-dev.txt`.
4. Run Pytest; tests gate later jobs.
5. Pull requests build the Docker image locally without publishing.
6. Pushes to `main` publish `ghcr.io/<repository>:<commit SHA>` with the
   workflow `GITHUB_TOKEN`.
7. The `deploy` job SSHs to staging and runs [deploy.sh](scripts/deploy.sh).
8. The deployed health endpoint is checked from the runner.

Docker publishing and staging deploy jobs are gated to pushes to `main`.
Pull-request Docker builds do not publish secrets or credentials.

## Staging server prerequisites

On the Linux server:

1. Install Docker and ensure the deployment SSH user can run Docker. Prefer a
   dedicated deployment account and Docker group membership over unrestricted
   `sudo`.
2. Open port 22 to the GitHub runner and the configured application port to
   the health-check source.
3. Add the public part of the deployment key to
   `~/.ssh/authorized_keys`.
4. Obtain the server's SSH host public key lines for `known_hosts`.
5. Ensure the deployment account can run Docker pull/run/rm and curl.
6. If GHCR is private, create a read-only package credential for the server
   and set it in `STAGING_GHCR_TOKEN`.

## GitHub secrets

Store these as repository or `staging` environment secrets:

| Secret | Purpose |
| --- | --- |
| `STAGING_SSH_HOST` | Staging hostname or IP |
| `STAGING_SSH_USER` | Dedicated SSH deployment account |
| `STAGING_SSH_KEY` | Private deployment SSH key |
| `STAGING_SSH_KNOWN_HOSTS` | Exact `known_hosts` entry for the server |
| `STAGING_GHCR_USERNAME` | GHCR deployment credential username |
| `STAGING_GHCR_TOKEN` | GHCR read credential |
| `STAGING_HEALTH_URL` | Public/local runner URL to `/health` |
| `STAGING_PORT` | Optional host port; defaults to `8000` |

The workflow should be attached to a protected `staging` environment in
GitHub. Reviewers and required approvals should be configured according to
the organization's policy.

The workflow publishes with `GITHUB_TOKEN` and uses separate secrets for
staging GHCR pull credentials. It does not print private keys or credentials;
SSH host keys are checked rather than disabled.

## Deployment architecture

```text
GitHub push
  -> test
  -> build and push image to GHCR
  -> SSH to Linux staging
  -> GHCR login
  -> docker pull commit-tagged image
  -> replace application container
  -> local health check
  -> runner health check
```

Deployment has not been executed in this workspace: no GitHub repository,
Actions run, SSH server, or staging secrets were available.

## Security

See [SECURITY.md](SECURITY.md) for the container root-user vulnerability,
impact, reproduction, remediation, local evidence, and remaining
considerations.

## Interview preparation

- Why do tests run before Docker build and deployment?
- What is the difference between a pull-request and push workflow job?
- Why should the SSH host key be verified?
- Why should deployment credentials be stored in GitHub secrets?
- Why should a container not run as root?
- Why can root in a container differ from host-root or container escape?
- What happens if Docker publishing succeeds but the health check fails?
- How would you roll back a failed staging deployment?
- Why should deployment images use immutable commit tags?
- What is the purpose of a GitHub environment and environment protection?
