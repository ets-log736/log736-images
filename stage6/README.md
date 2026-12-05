# Stage 6 candidate infrastructure (promoted to `releases/v2/`)

> **Note:** The Stage 6 harness implementation and tests have been promoted to
> [../releases/v2/](../releases/v2/) as the single canonical v2 release path.
> To avoid maintaining duplicated harness sources, duplicate files under
> `stage6/` were retired; exact historical Stage 6 candidate artifacts remain
> preserved at Git commit `ce62a2275`.

Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s releases/v2 -v`
or `./releases/v2/verify.sh` from this repository.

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
