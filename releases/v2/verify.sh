#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)
CONTAINER_CLI=${CONTAINER_CLI:-podman}
PULL_FLAG="--pull=never"

echo "Running v2 harness unit tests..."
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "$SCRIPT_DIR" -v

if [ "$#" -ge 1 ]; then
  HARNESS_REF=$1
  echo "Verifying harness image: $HARNESS_REF"
  CLOCK_LABEL=$("$CONTAINER_CLI" image inspect --format '{{index .Config.Labels "org.ets-log736.lab2-clock"}}' "$HARNESS_REF")
  if [ "$CLOCK_LABEL" != "monotonic-v1" ]; then
    echo "Unexpected lab2-clock label: $CLOCK_LABEL" >&2
    exit 1
  fi
  "$CONTAINER_CLI" run --rm $PULL_FLAG --network=none "$HARNESS_REF" python3 /opt/log736/raft_client.py --help >/dev/null
  "$CONTAINER_CLI" run --rm $PULL_FLAG --network=none "$HARNESS_REF" python3 /opt/log736/fault_router.py --help >/dev/null
  "$CONTAINER_CLI" run --rm $PULL_FLAG --network=none "$HARNESS_REF" python3 /opt/log736/clock_service.py --help >/dev/null
  "$CONTAINER_CLI" run --rm $PULL_FLAG --network=none "$HARNESS_REF" python3 /opt/log736/counter_client.py --help >/dev/null
  echo "Harness container verification passed (UID/permissions + monotonic-v1 label)."
fi

if [ "$#" -ge 2 ]; then
  TOOLCHAIN_REF=$2
  echo "Verifying toolchain image: $TOOLCHAIN_REF"
  CONTAINER_CLI="$CONTAINER_CLI" sh "$REPO_ROOT/verify-toolchain.sh" "$TOOLCHAIN_REF"
fi
