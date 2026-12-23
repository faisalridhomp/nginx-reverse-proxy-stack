#!/usr/bin/env bash
# Poll the stack's /health endpoint (through nginx) until it answers 200
# or the retry budget runs out.
#
# Usage:
#   ./scripts/healthcheck.sh
#   BASE_URL=http://localhost:9090 RETRIES=30 ./scripts/healthcheck.sh
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"
RETRIES="${RETRIES:-15}"
DELAY_SECONDS="${DELAY_SECONDS:-2}"
URL="${BASE_URL%/}/health"

if ! command -v curl >/dev/null 2>&1; then
  echo "healthcheck: curl is required but not found in PATH" >&2
  exit 2
fi

attempt=1
while [ "$attempt" -le "$RETRIES" ]; do
  if body="$(curl -fsS --max-time 5 "$URL" 2>/dev/null)"; then
    echo "healthcheck: OK ${URL} -> ${body}"
    exit 0
  fi
  echo "healthcheck: attempt ${attempt}/${RETRIES} failed for ${URL}" >&2
  attempt=$((attempt + 1))
  if [ "$attempt" -le "$RETRIES" ]; then
    sleep "$DELAY_SECONDS"
  fi
done

echo "healthcheck: FAILED ${URL} did not return 200 after ${RETRIES} attempts" >&2
exit 1
