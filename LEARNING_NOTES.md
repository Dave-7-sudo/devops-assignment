# Learning and Interview Notes

These notes explain the concepts used in this project and provide suggested
answers for interview preparation.

## CI versus CD

**CI (continuous integration)** repeatedly integrates code and runs automated
checks such as tests and builds. **CD** may mean continuous delivery or
continuous deployment. This project demonstrates continuous delivery-style
automation to a staging environment: the workflow builds and publishes an image
and attempts deployment, subject to environment configuration and checks.

## GitHub Actions

A workflow is YAML that reacts to events and runs jobs on runners. This project
uses push and pull-request events, a test job, pull-request image builds,
commit-tagged GHCR publishing on pushes, and staging deployment. Jobs can
depend on other jobs, so deployment only follows successful required jobs.

## Docker images versus containers

A Docker image is an immutable package containing the application filesystem
and startup configuration. A container is a running instance of that image.
Images are built and stored/tagged; containers are created from images.

## Dockerfile instructions

- `FROM` selects the base image.
- `ENV` sets image environment variables.
- `WORKDIR` sets the working directory.
- `RUN` executes build-time commands.
- `COPY` adds files to the image.
- `USER` sets the runtime identity.
- `EXPOSE` documents the application port.
- `CMD` provides the default process.

`EXPOSE` does not publish a port; `docker run -p` or the platform configuration
does that mapping.

## Pytest

Pytest discovers test functions, executes assertions, and reports failures.
The project tests the welcome, health, and information endpoints and uses
FastAPI's test client/HTTPX integration.

## GitHub Container Registry

GHCR stores container images. The workflow authenticates with the
automatically provided `GITHUB_TOKEN` and publishes a commit-SHA-tagged image.
Staging needs an account that can read the published image.

## SSH authentication

SSH uses cryptographic keys or passwords to authenticate. This project uses a
deployment private key on the runner and authorizes its public key on the Linux
server. The workflow verifies the server's host key rather than disabling
verification.

## GitHub Actions secrets

Secrets store deployment credentials outside source code and workflow logs.
They can be scoped to a repository or environment. Environment secrets are
available only to jobs using that environment. The project uses staging secrets
for SSH and GHCR. Secrets should be least-privilege and rotated.

## Staging versus production

Staging approximates production for validation before release. It should use
controlled configuration and realistic infrastructure while remaining separate
from production credentials and data. It is not necessarily the same as a
production environment.

## Non-root Docker users

Creating and switching to a dedicated user reduces the privileges available to
the application process inside the container. The current image creates
`appgroup` and `appuser` and uses `USER appuser`. Running non-root does not
guarantee container or host security and should be combined with other controls.

## Health checks

The `/health` endpoint returns `{"status":"healthy"}`. The deployment script
checks the container locally and the workflow can check a configured external
URL. A health check indicates application availability, not every possible
application or dependency failure.

## Image versioning and rollback

The workflow tags images with commit SHAs, making deployments traceable and
potentially reproducible. Rollback requires retaining and redeploying a known
good image. The current script removes and replaces the named container rather
than implementing automatic rollback or zero-downtime deployment.

## Interview questions and suggested answers

### Why do tests run before Docker build and deployment?

To fail early and prevent downstream work from proceeding with known test
failures. In this workflow, later jobs depend on the test job.

### What is the difference between CI and CD?

CI repeatedly integrates and validates changes. CD adds controlled delivery or
deployment automation. Continuous delivery generally still requires a release
decision, while continuous deployment can automate the release itself.

### What happens in this project's pull-request and push workflows?

Both run tests. Pull requests also build the Docker image without publishing.
Pushes to `main` additionally publish a commit-tagged GHCR image and attempt
staging deployment.

### Why should SSH host keys be verified?

Host-key verification helps prevent connection to an unintended or impersonating
server. Disabling checking removes that protection.

### Why should deployment credentials be secrets?

Private keys and tokens grant access to systems. Keeping them in secrets avoids
source-control exposure and lets GitHub and repository administrators control
access. Secrets still need least privilege and rotation.

### Does running a container as root imply container escape?

No. Root in a container is a privilege and impact consideration, not proof of
escape. Escape depends on vulnerabilities or misconfiguration in the kernel,
runtime, host, or container setup.

### What happens if publication succeeds but deployment health verification fails?

The deployment job fails and the staging container may be running but not
considered healthy. The deployment needs investigation, and a later rollback or
remediation should use a known good image/container state.

### How could rollback be implemented?

Keep known good commit-tagged images, store the last successful deployment
reference, and redeploy that tag after validation. The current script does not
implement automatic rollback.

### Why use commit-SHA image tags?

A SHA tag identifies the source revision and avoids relying only on a mutable
tag such as `latest`. It also makes deployment traceability and rollback easier.

### What is the purpose of a GitHub environment?

An environment can apply protection rules and separate environment-scoped
configuration and approvals. The project associates the deployment job with
`staging`, subject to repository configuration.

## Related documentation

- [README.md](README.md)
- [DEPLOYMENT.md](DEPLOYMENT.md)
- [SECURITY.md](SECURITY.md)
