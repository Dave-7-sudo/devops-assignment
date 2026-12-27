set -euo pipefail

image="${1:?Image argument is required}"
port="${2:-8000}"

GHCR_USERNAME="$(printf '%s' "${GHCR_USERNAME_B64:?}" | base64 -d)"
GHCR_TOKEN="$(printf '%s' "${GHCR_TOKEN_B64:?}" | base64 -d)"
export GHCR_USERNAME GHCR_TOKEN

printf '%s' "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USERNAME" --password-stdin
docker pull "$image"
docker rm -f devops-demo-api >/dev/null 2>&1 || true
docker run -d \
  --name devops-demo-api \
  --restart unless-stopped \
  -e APP_ENVIRONMENT=staging \
  -p "${port}:8000" \
  "$image"

for attempt in $(seq 1 30); do
  if response="$(curl --fail --silent "http://127.0.0.1:${port}/health")"; then
    test "$response" = '{"status":"healthy"}'
    docker logout ghcr.io >/dev/null 2>&1 || true
    exit 0
  fi
  sleep 2
done

docker logout ghcr.io >/dev/null 2>&1 || true
echo "Deployed container failed its local health check" >&2
exit 1
