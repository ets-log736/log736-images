# Stage 6 candidate infrastructure (archived; promoted to `releases/v2/`)

> **Note:** The validated candidate recipes from this directory have been
> promoted into the versioned release workflow under `releases/v2/`. This
> directory is retained intact for historical A2026 candidate provenance.

This directory is deliberately outside the existing automatic image publication
paths. Do not replace the historical `:a2026` tags or copy this candidate into the
canonical harness until the separate reference and full-cohort validation has
passed and the course owner has approved the changed evaluation environment.

`Containerfile.harness` overlays `raft_client.py`, `fault_router.py` and `scenario_clock.py` on an explicitly supplied
immutable local harness image. Build with `--pull=never --network=none`; use a
new local tag or immutable ID. The client retries with a stable logical request
ID, unique per-wire IDs, dynamically prioritized leader hints, a bounded total
operation deadline, and a short round backoff. A command is bounded by the next
scheduled action, or by its operation budget if last. Timeouts remain visible;
subsequent planned actions still execute. No synthetic success or new command is
introduced. Changed retry timing is an evaluation-environment change and must
be evaluated uniformly, not applied only to failed students.

Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s stage6 -v` from
this repository. These tests exercise the client protocol without Podman.

`Containerfile.toolchain` is an optional offline overlay for an explicitly
approved vendor Linux/amd64 Go distribution. Stage it in a private native build
context together with the approved archive named `go.tar.gz`. The operator must
independently obtain its trusted SHA-256 and exact version; the build checks
both, never downloads a toolchain, and sets offline Go environment variables.
This does not supply missing dependencies or prove submitted builds work.
Keep any artifact outside the tracked source tree. The existing base and image
tags are not modified. The separate public VM must also have an approved
compatible Go installed and pass the existing worker minimum-version probes.

The `org.ets-log736.lab2-clock=monotonic-v1` image label enables the private
Lab 2 evaluator's shared monotonic epoch. The router forwards traffic without
faults until the host atomically publishes the epoch after TCP readiness of
all endpoints. Router and client read the same read-only directory, confirm
the epoch before it starts, and record timing observations. Neither the
student nodes nor the scenario content are changed. Without the opt-in clock
argument, the router and client retain their standalone startup-based clocks
(e.g. frozen public runners); no synchronization claim is made for those.
