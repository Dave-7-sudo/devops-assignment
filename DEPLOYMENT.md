# Staging Deployment

This project uses GitHub Actions to test and publish a Docker image, then
deploy it to a Linux staging server over SSH.

No staging server address, credentials, or deployment URL are stored in this
repository. A successful staging deployment is not claimed until the configured
environment completes and health checks pass.

## Deployment architecture

```text
Push to main
  -> test
  -> build and push commit-tagged image to GHCR
  -> SSH to Linux staging
  -> authenticate to GHCR
  -> pull image
  -> replace devops-demo-api container
  -> check container health locally
  -> check configured external health URL
```

Pull requests targeting `main` run tests and build the Docker image but do not
publish or deploy.

## GitHub Actions workflow

[`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) defines these jobs:

| Job | Trigger | Purpose |
| --- | --- | --- |
| `test` | Push or pull request | Set up Python, install dependencies, and run Pytest |
| `docker-build-pr` | Pull request | Build the Docker image without publishing |
| `publish` | Push to `main` | Build and push `ghcr.io/<repository>:<commit SHA>` |
| `deploy` | Push to `main` after publish | Deploy through SSH and verify health |

The workflow uses least-privilege top-level permissions and adds `packages:
write` to the publish job. Deployment is associated with the GitHub
`staging` environment.

## GHCR publishing

On a push to `main`, the workflow logs in to `ghcr.io` with the automatically
provided `GITHUB_TOKEN` and publishes an image tagged with the commit SHA.
The publish job output supplies that image reference to the deployment job.

Repository package visibility and access settings must allow the intended
staging credential to read the image.

## Linux staging server requirements

The staging server should provide:

- A supported Linux distribution
- Docker Engine and the Docker CLI
- Bash
- `curl`
- OpenSSH server
- Network access to GHCR
- Network access for the GitHub-hosted runner to initiate SSH
- An application port reachable by the configured health checker

The deployment account should be dedicated and unprivileged on the operating
system. It needs Docker access sufficient to pull, run, inspect, remove, and
log out of containers. Using Docker group membership or an approved privilege
boundary should be preferred over broadly granting unrestricted `sudo`.

## Docker installation prerequisites

Install Docker using the distribution's supported repository or installation
method. Confirm:

```bash
docker --version
docker ps
curl --version
```

The deployment account must be able to run `docker ps` without relying on
interactive elevation.

## SSH authentication

1. Create a separate SSH key pair for deployment.
2. Add only the public key to the deployment account's
   `~/.ssh/authorized_keys`.
3. Protect the private key and store it as `STAGING_SSH_KEY` in GitHub Actions.
4. Restrict firewall access to required SSH sources where practical.
5. Avoid using a personal account or reusable administrative key.

The private key should be kept outside the repository. GitHub Actions writes it
to a temporary file with owner-only permissions before connecting.

## SSH host-key verification

Obtain and record the staging server's SSH host public key lines through a
trusted server/network administrator. Store the resulting `known_hosts` content
in `STAGING_SSH_KNOWN_HOSTS`.

The workflow sets `StrictHostKeyChecking=yes` and supplies a known-hosts file.
It should not be changed to disable host-key verification as a shortcut.

Example of obtaining a host key from an administrator-controlled workstation:

```bash
ssh-keyscan -H <staging-host>
```

Replace `<staging-host>` with the actual host. Validate the returned key through
the server owner or another trusted channel before storing it.

## GitHub secrets

Configure these as repository secrets or secrets on the GitHub `staging`
environment. Environment secrets are only available when the job uses that
environment.

| Secret | Purpose |
| --- | --- |
| `STAGING_SSH_HOST` | Staging hostname or IP address |
| `STAGING_SSH_USER` | Dedicated deployment account |
| `STAGING_SSH_KEY` | Private deployment SSH key |
| `STAGING_SSH_KNOWN_HOSTS` | Verified host-key/`known_hosts` lines |
| `STAGING_GHCR_USERNAME` | Username for the staging GHCR pull credential |
| `STAGING_GHCR_TOKEN` | GHCR read credential |
| `STAGING_HEALTH_URL` | URL of the deployed `/health` endpoint |
| `STAGING_PORT` | Optional host port; workflow defaults to `8000` |

If `STAGING_PORT` is not configured, the workflow deploys the container to
host port `8000`. `STAGING_HEALTH_URL` must point to a reachable `/health`
endpoint for the GitHub-hosted runner.

Configure environment protection rules and required reviewers according to
organizational policy.

## Deployment process

The deploy job:

1. Validates that required secrets are present.
2. Writes the SSH key and known-hosts data to temporary runner files.
3. Connects to the staging server and sends [scripts/deploy.sh](scripts/deploy.sh).
4. Logs in to GHCR on the staging server.
5. Pulls the commit-tagged image.
6. Removes the previous named container.
7. Starts `devops-demo-api` with `APP_ENVIRONMENT=staging`.
8. Performs a local container health check.
9. Runs an external health check from the GitHub runner.

The script replaces the existing container by name and is not a zero-downtime
deployment mechanism.

## Health-check verification

The deployed application should return:

```json
{"status":"healthy"}
```

The server-side script checks
`http://127.0.0.1:${port}/health`. The workflow separately checks
`STAGING_HEALTH_URL`. Both checks require the expected response and a successful
HTTP request.

## Troubleshooting

| Symptom | Checks |
| --- | --- |
| Deploy secret validation fails | Confirm repository/environment secret scope and names |
| SSH authentication fails | Check key format, authorized key, account, permissions, and firewall |
| Host-key verification fails | Refresh and validate `known_hosts` through a trusted channel |
| GHCR pull fails | Confirm image visibility and staging credential read permissions |
| Container starts but health fails | Inspect `docker logs devops-demo-api`, port mapping, and firewall |
| External health check fails | Confirm `STAGING_HEALTH_URL` and network routing |
| Previous container remains | Confirm Docker account permissions and remove/inspect the named container |

Use GitHub Actions logs and server-side `docker logs devops-demo-api` for
diagnosis. Do not print private keys or credentials in logs.

## Security recommendations

- Use separate, least-privilege SSH and GHCR credentials.
- Protect and rotate keys and tokens.
- Verify SSH host keys.
- Protect the `staging` environment with appropriate approvals.
- Limit SSH firewall access.
- Keep Docker socket and privileged-container access restricted.
- Consider image scanning and an explicit rollback policy.

Related security analysis: [SECURITY.md](SECURITY.md).
