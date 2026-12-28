# Container Security: Application Running as Root

## Vulnerability title

Docker application process runs with root privileges.

## Description

The initial [Dockerfile](Dockerfile) did not contain a `USER` instruction.
The `python:3.12-slim` base image therefore supplied its default root runtime
identity, and Uvicorn started as UID 0.

Running a container process as root means the process has root privileges
inside the container by default. This increases the possible impact of an
application compromise and may interact with misconfigured mounts, capabilities,
or runtime policies. It does not automatically allow container escape; escape
requires separate vulnerable host, kernel, runtime, or configuration conditions.

## Vulnerable Docker configuration

The initial configuration did not switch users:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Why root increases security risk

If application code or a dependency is compromised, root privileges can provide
broader access to the container filesystem and processes, and to any sensitive
data exposed through mounts or environment variables. The container runtime,
host controls, and platform policy may limit some actions, but root privileges
remove one useful application-level barrier.

## Potential impact

Depending on the container and host configuration, a compromise could result
in modification or deletion of writable application files, access to secrets
available to the container, misuse of permitted Linux capabilities, or stronger
attempts against misconfigured volumes and services.

## Reproduction instructions

Using the vulnerable configuration in place of the current [Dockerfile](Dockerfile):

```bash
docker build -t devops-demo-api:vulnerable .
docker run -d --name devops-demo-vulnerable \
  -p 8000:8000 devops-demo-api:vulnerable
docker exec devops-demo-vulnerable id
```

The verified vulnerable build produced:

```text
uid=0(root) gid=0(root) groups=0(root)
```

`docker inspect --format '{{.Config.User}}' devops-demo-vulnerable` can also
help identify an image-level user setting. Check both image configuration and
runtime `id`, because runtime overrides can differ.

## Remediation

The current [Dockerfile](Dockerfile) creates a dedicated system group and user,
copies application files with appropriate ownership, and switches runtime
identity before starting Uvicorn:

```dockerfile
RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser

COPY --chown=appuser:appgroup app ./app

USER appuser
```

Dependency installation remains a build-time root operation because packages
are installed into the system Python environment before the runtime `USER`
instruction. This is distinct from running the application itself as root.
Credentials and secrets should not be placed in the Dockerfile.

## Verification evidence

### Verified locally

The remediated image was built and started in the development environment.
Runtime identity was verified as:

```text
uid=100(appuser) gid=101(appgroup) groups=101(appgroup)
```

The remediated container's health endpoint was also verified locally:

```powershell
curl.exe --fail --show-error http://127.0.0.1:8001/health
```

The response was:

```json
{"status":"healthy"}
```

The Docker build and the non-root runtime check were performed locally.
GitHub Actions image publication was observed as successful in one GitHub run,
but deployment evidence should not be inferred from that result.

### Planned or not yet verified

- End-to-end SSH staging deployment
- Staging health URL verification
- Container image scanning
- Runtime policy enforcement in an orchestrator

These items require external staging infrastructure or additional tooling.

## Remaining security considerations

- Review and update the pinned base image and dependencies.
- Scan images and dependencies and define a remediation policy.
- Keep secrets out of images, source code, and workflow logs.
- Mount only required volumes and prefer read-only application filesystem
  mounts where compatible.
- Restrict Docker socket access and privileged container use.
- Consider dropping Linux capabilities and applying a read-only/non-root
  runtime policy at the platform level.
- Protect SSH private keys and GHCR credentials using least privilege.
- Verify SSH host keys instead of disabling host-key checks.

For staging setup and credential handling, see [DEPLOYMENT.md](DEPLOYMENT.md).
