#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)

CONTAINER_CLI=${CONTAINER_CLI:-podman}
IMAGE_REGISTRY=${IMAGE_REGISTRY:-localhost}
IMAGE_OWNER=${IMAGE_OWNER:-log736}
IMAGE_TAG=${IMAGE_TAG:?Set IMAGE_TAG (e.g. v2 or h2027); historical a2026 is protected}
MODE=${1:-standalone}

valid_token() {
  printf '%s' "$1" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*$'
}

if ! printf '%s' "$IMAGE_REGISTRY" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._:-]*$' || \
   ! valid_token "$IMAGE_OWNER" || ! valid_token "$IMAGE_TAG"; then
  echo "Invalid IMAGE_REGISTRY, IMAGE_OWNER, or IMAGE_TAG format." >&2
  exit 2
fi

LOWER_TAG=$(printf '%s' "$IMAGE_TAG" | tr '[:upper:]' '[:lower:]')
if [ "$LOWER_TAG" = "a2026" ] || [ "$LOWER_TAG" = "latest" ]; then
  echo "Refusing to build or overwrite protected tag :$IMAGE_TAG" >&2
  exit 2
fi

HARNESS_REF="${IMAGE_REGISTRY}/${IMAGE_OWNER}/harness:${IMAGE_TAG}"
TOOLCHAIN_REF="${IMAGE_REGISTRY}/${IMAGE_OWNER}/toolchain:${IMAGE_TAG}"

if [ "$MODE" = "overlay" ]; then
  BASE_HARNESS=${BASE_HARNESS:?Set BASE_HARNESS to an immutable local base image ID}
  "$CONTAINER_CLI" build --pull=never --network=none \
    -f "$SCRIPT_DIR/Containerfile.harness.overlay" \
    --build-arg "BASE_IMAGE=$BASE_HARNESS" \
    -t "$HARNESS_REF" \
    "$REPO_ROOT"
  echo "Built offline harness overlay: $HARNESS_REF"
elif [ "$MODE" = "standalone" ]; then
  "$CONTAINER_CLI" build \
    -f "$SCRIPT_DIR/Containerfile.harness" \
    -t "$HARNESS_REF" \
    "$REPO_ROOT"
  "$CONTAINER_CLI" build \
    -f "$SCRIPT_DIR/Containerfile.toolchain.base" \
    -t "$TOOLCHAIN_REF" \
    "$REPO_ROOT"
  echo "Built standalone v2 images:"
  echo "  $TOOLCHAIN_REF"
  echo "  $HARNESS_REF"
else
  echo "Usage: $0 [standalone|overlay]" >&2
  exit 2
fi
