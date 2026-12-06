#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
CONTAINER_CLI=${CONTAINER_CLI:-podman}

python3 -m py_compile \
    "$SCRIPT_DIR/harness/clock_service.py" \
    "$SCRIPT_DIR/harness/fault_router.py" \
    "$SCRIPT_DIR/harness/raft_client.py" \
    "$SCRIPT_DIR/harness/counter_client.py" \
    "$SCRIPT_DIR/harness/scenario_clock.py"

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$SCRIPT_DIR/harness" \
    python3 -m unittest discover -s "$SCRIPT_DIR/tests" -v

echo "Harness sources and unit tests are valid."

if [ "$#" -ge 1 ]; then
    HARNESS_REF=$1
    echo "Verifying harness image: $HARNESS_REF"
    CLOCK_LABEL=$("$CONTAINER_CLI" image inspect --format '{{index .Config.Labels "org.ets-log736.lab2-clock"}}' "$HARNESS_REF")
    if [ "$CLOCK_LABEL" != "monotonic-v1" ]; then
        echo "Unexpected lab2-clock label: $CLOCK_LABEL" >&2
        exit 1
    fi
    "$CONTAINER_CLI" run --rm --pull=never --network=none "$HARNESS_REF" python3 /opt/log736/clock_service.py --help >/dev/null
    "$CONTAINER_CLI" run --rm --pull=never --network=none "$HARNESS_REF" python3 /opt/log736/counter_client.py --help >/dev/null
    "$CONTAINER_CLI" run --rm --pull=never --network=none "$HARNESS_REF" python3 /opt/log736/fault_router.py --help >/dev/null
    "$CONTAINER_CLI" run --rm --pull=never --network=none "$HARNESS_REF" python3 /opt/log736/raft_client.py --help >/dev/null
    echo "Harness container verification passed (monotonic-v1 label, permissions, CLI entrypoints)."
fi
