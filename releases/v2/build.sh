#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

IMAGE_REGISTRY=${IMAGE_REGISTRY:-localhost}
IMAGE_OWNER=${IMAGE_OWNER:-log736}
IMAGE_TAG=${IMAGE_TAG:?Set IMAGE_TAG (e.g. v2 or h2027); historical a2026 is protected}
MODE=${1:-standalone}

if [ "$IMAGE_TAG" = "a2026" ]; then
  echo "Refusing to build or overwrite protected historical tag :a2026" >&2
  exit 2
fi

HARNESS_REF="${IMAGE_REGISTRY}/${IMAGE_OWNER}/harness:${IMAGE_TAG}"
TOOLCHAIN_REF="${IMAGE_REGISTRY}/${IMAGE_OWNER}/toolchain:${IMAGE_TAG}"

if [ "$MODE" = "overlay" ]; then
  BASE_HARNESS=${BASE_HARNESS:?Set BASE_HARNESS to an immutable local base image ID}
  podman build --pull=never --network=none \
    -f "$SCRIPT_DIR/Containerfile.harness.overlay" \
    --build-arg "BASE_IMAGE=$BASE_HARNESS" \
    -t "$HARNESS_REF" \
    "$SCRIPT_DIR"
  echo "Built offline harness overlay: $HARNESS_REF"
elif [ "$MODE" = "standalone" ]; then
  podman build \
    -f "$SCRIPT_DIR/Containerfile.harness" \
    -t "$HARNESS_REF" \
    "$SCRIPT_DIR"
  podman build \
    -f "$SCRIPT_DIR/Containerfile.toolchain.base" \
    -t "$TOOLCHAIN_REF" \
    "$SCRIPT_DIR"
  echo "Built standalone v2 images:"
  echo "  $TOOLCHAIN_REF"
  echo "  $HARNESS_REF"
else
  echo "Usage: $0 [standalone|overlay]" >&2
  exit 2
fi
