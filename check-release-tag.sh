#!/bin/sh
set -eu

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <registry> <owner> <image_tag>" >&2
    exit 2
fi

REGISTRY=$1
OWNER=$2
IMAGE_TAG=$3
CONTAINER_CLI=${CONTAINER_CLI:-docker}

if ! printf '%s' "$REGISTRY" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._:-]*$' || \
   ! printf '%s' "$OWNER" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*$' || \
   ! printf '%s' "$IMAGE_TAG" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*$'; then
    echo "Invalid registry, owner, or image_tag input format." >&2
    exit 2
fi

LOWER_TAG=$(printf '%s' "$IMAGE_TAG" | tr '[:upper:]' '[:lower:]')
if [ "$LOWER_TAG" = "latest" ]; then
    echo "Refusing mutable release tag :$IMAGE_TAG." >&2
    exit 2
fi

check_remote_tag_absent() {
    REF=$1
    set +e
    case "$(basename -- "$CONTAINER_CLI")" in
        skopeo)
            OUT=$("$CONTAINER_CLI" inspect --raw "docker://$REF" 2>&1)
            RC=$?
            ;;
        *)
            OUT=$("$CONTAINER_CLI" manifest inspect "$REF" 2>&1)
            RC=$?
            ;;
    esac
    set -e

    if [ "$RC" -eq 0 ]; then
        echo "Refusing to overwrite existing published release tag: $REF" >&2
        exit 2
    fi

    if printf '%s' "$OUT" | grep -qiE 'manifest unknown|no such manifest|name unknown|not found'; then
        echo "Release tag not yet published: $REF"
        return 0
    fi

    echo "Unable to verify remote tag status for $REF (rc=$RC): $OUT" >&2
    exit 2
}

check_remote_tag_absent "${REGISTRY}/${OWNER}/toolchain:${IMAGE_TAG}"
check_remote_tag_absent "${REGISTRY}/${OWNER}/harness:${IMAGE_TAG}"
