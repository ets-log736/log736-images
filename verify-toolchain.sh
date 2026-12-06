#!/bin/sh
set -eu

IMAGE=${1:-localhost/log736/toolchain:v3-local}
CONTAINER_CLI=${CONTAINER_CLI:-podman}

"$CONTAINER_CLI" run --rm --pull=never --network=none "$IMAGE" bash -c '
set -eu

cat /etc/os-release | grep PRETTY_NAME
echo "C:      $(gcc --version | head -n 1)"
echo "C++:    $(g++ --version | head -n 1)"
echo "Make:   $(make --version | head -n 1)"
echo "Go:     $(go version)"
echo "Javac:  $(javac -version 2>&1)"
echo "Java:   $(java -version 2>&1 | head -n 1)"
echo "Python: $(python3 --version)"
echo "Pytest: $(python3 -m pytest --version | head -n 1)"
echo "Node:   $(node --version)"
echo "npm:    $(npm --version)"
echo "Git:    $(git --version)"
echo "ip:     $(command -v ip)"
echo "ping:   $(command -v ping)"
echo "nc:     $(command -v nc)"
echo "curl:   $(command -v curl)"
'
