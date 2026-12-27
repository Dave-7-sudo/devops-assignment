# Security: Container Running as Root

## 1. Vulnerability title

Docker application process runs with root privileges.

## 2. Vulnerable configuration

The initial Dockerfile did not contain a `USER` instruction. The
`python:3.12-slim` base defaults to root, and Docker therefore started the
Uvicorn process as UID 0.

The vulnerable configuration was:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 3. Why root access increases risk

If application code or a dependency is compromised, root privileges inside the
container provide broader access to the container filesystem, configuration,
processes, and mounted volumes. Kubernetes or Docker runtime policy and
host protections may provide additional boundaries, but application-level
privilege increases the damage available before those boundaries are enforced.

Running as root does not automatically allow an attacker to escape a container.
Escape is a separate, usually host/runtime/kernel vulnerability-dependent
outcome.

## 4. Potential impact

A compromise could include modification or deletion of writable application
files, access to mounted secrets available to the container, misuse of root
container capabilities, or stronger attempts against misconfigured mounts,
runtime settings, or host services.

## 5. Reproduce and identify

The historical vulnerable image can be reproduced by using the configuration
shown above in place of the remediated Dockerfile:

```text
docker build -t devops-demo-api:vulnerable .
docker run -d --name devops-demo-vulnerable -p 8000:8000 devops-demo-api:vulnerable
docker exec devops-demo-vulnerable id
```

The result in the verified initial build was:

```text
uid=0(root) gid=0(root) groups=0(root)
```

`docker inspect --format '{{.Config.User}}' devops-demo-vulnerable` may be
empty for an image that inherits the base image's default root user. Check both
this setting and the result of `id` because image defaults and runtime overrides
can differ.

## 6. Remediation

The remediated Dockerfile creates dedicated system group and user accounts,
copies application files for that user, and switches runtime identity:

```dockerfile
RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser

COPY --chown=appuser:appgroup app ./app

USER appuser
```

The application dependency installation remains a root build step because it
occurs before the runtime `USER` switch and writes system Python packages.
Runtime credentials and host secrets should not be placed in the Dockerfile.

## 7. Evidence of remediation

In this workspace, the remediated image was built and started locally. The
following runtime identity check was verified:

```text
uid=100(appuser) gid=101(appgroup) groups=101(appgroup)
```

The remediated container's health endpoint was also verified with
`curl.exe --fail --show-error http://127.0.0.1:8001/health`, returning:

```json
{"status":"healthy"}
```

These are local results; GitHub Actions publication and SSH staging deployment
have not been run because repository/GitHub/staging credentials were not
available to this implementation environment.

## 8. Remaining considerations

- Pin and review base-image and Python dependency updates.
- Prefer digest-pinned production base images where an approved update policy
  exists.
- Run with read-only application filesystem and minimal writable volumes where
  compatible.
- Add capability dropping and a non-root/container policy in orchestration.
- Protect SSH private keys and known-hosts values as GitHub secrets.
- Use least-privilege GHCR and staging deployment credentials.
- Scan images and dependencies and establish a vulnerability-remediation policy.
- Keep Docker socket and privileged/container-management access tightly
  restricted.
