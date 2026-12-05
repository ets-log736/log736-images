# LOG736 v2 Infrastructure Images

This directory contains the single canonical v2 release recipes and unit tests
for the LOG736 public harness (`fault_router.py`, `raft_client.py`,
`scenario_clock.py`) alongside the shared base `harness/clock_service.py` and
`harness/counter_client.py` services and `Containerfile.toolchain.base`. It
promotes the synchronized Lab 2 scenario clock
(`org.ets-log736.lab2-clock="monotonic-v1"`), documented Raft client
compatibility (`client_response` and `client_command_response`), and
umask-independent `0644` permissions for non-root UID `65532:65532`.

## Build locally

```sh
# Standalone build under a custom registry/owner/tag (never a2026 or latest):
IMAGE_REGISTRY=localhost IMAGE_OWNER=myorg IMAGE_TAG=v2 ./build.sh standalone

# Or offline overlay onto an approved immutable local harness image ID:
BASE_HARNESS=sha256:... IMAGE_TAG=v2-local ./build.sh overlay
```

`build.sh` builds from the repository root context so shared `harness/` files
and historical A2026 recipes stay single-sourced.

## Verify

```sh
./verify.sh
# Or with built image references:
./verify.sh localhost/myorg/harness:v2 localhost/myorg/toolchain:v2
```

## Offline Go toolchain overlay (`Containerfile.toolchain`)

`Containerfile.toolchain` builds an offline overlay when an instructor supplies
an explicitly verified `go.tar.gz` archive in a private native build context
with `GO_SHA256` and `GO_VERSION` build arguments. It never downloads from the
network.
