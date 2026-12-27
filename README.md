# DevOps Demo API

A small Python FastAPI application created for a DevOps internship assignment.
It demonstrates automated tests, Docker containerization, GitHub Actions,
GitHub Container Registry (GHCR), and deployment to a Linux staging host.

## Technology stack

- Python 3.12
- FastAPI and Uvicorn
- Pytest and HTTPX
- Docker
- GitHub Actions
- GHCR
- Linux and SSH

## Application endpoints

| Endpoint | Response |
| --- | --- |
| `GET /` | Welcome message and application version |
| `GET /health` | Application health status |
| `GET /info` | Application name, version, and environment |

The environment defaults to `development` and can be set with
`APP_ENVIRONMENT`.

## Project structure

```text
app/main.py                  FastAPI application
tests/test_main.py           Endpoint tests
.github/workflows/ci-cd.yml  CI/CD workflow
scripts/deploy.sh            Staging deployment script
Dockerfile                   Container configuration
requirements.txt             Runtime dependencies
requirements-dev.txt         Test dependencies
SECURITY.md                  Security analysis
DEPLOYMENT.md                Staging deployment guide
LEARNING_NOTES.md            Personal learning and interview notes
```

## Local setup

Requires Python 3.12.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

### Linux or macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Run locally

PowerShell:

```powershell
$env:APP_ENVIRONMENT="development"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Linux/macOS:

```bash
export APP_ENVIRONMENT=development
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` and the [health endpoint](http://127.0.0.1:8000/health).

## Tests

```bash
python -m pytest -v
```

The test suite covers the three application endpoints.

## Docker

Build and run the image:

```bash
docker build -t devops-demo-api:local .
docker run --rm -d --name devops-demo-api -p 8000:8000 devops-demo-api:local
```

Verify it:

```bash
curl --fail http://127.0.0.1:8000/health
docker exec devops-demo-api id
```

PowerShell can use `curl.exe --fail http://127.0.0.1:8000/health`.

## CI/CD

[`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) runs for pushes
and pull requests targeting `main`.

- The test job installs dependencies and runs Pytest.
- Pull requests build the Docker image.
- Pushes to `main` publish a commit-tagged image to GHCR.
- The deployment job connects to the configured Linux staging server over SSH
  and replaces the running container.
- The workflow then performs local and runner-side health checks.

Staging deployment depends on repository/environment secrets and an accessible
Linux host. Deployment has not been verified end-to-end in this project;
missing staging configuration currently prevents the deployment job in GitHub
Actions from completing.

See [DEPLOYMENT.md](DEPLOYMENT.md) for the staging architecture and setup,
[SECURITY.md](SECURITY.md) for the Docker root-user vulnerability analysis,
and [LEARNING_NOTES.md](LEARNING_NOTES.md) for personal learning notes.
