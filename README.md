# LOG736 Images

Public container images used by the LOG736 laboratory infrastructure.

Both images are based on Ubuntu 24.04.

## Toolchain

```text
ghcr.io/ets-log736/toolchain:a2026
```

Contains:

- C and C++ (`gcc`, `g++`, `make`)
- Go
- Java 21
- Python 3
- Node.js and npm
- Git and basic Unix tools

Pull:

```sh
podman pull ghcr.io/ets-log736/toolchain:a2026
```

Verify:

```sh
./verify-toolchain.sh ghcr.io/ets-log736/toolchain:a2026
```

## Public harness

```text
ghcr.io/ets-log736/harness:a2026
```

Contains the public Lab 1 infrastructure services:

- simulated local clock;
- NDJSON fault router.

Pull:

```sh
podman pull ghcr.io/ets-log736/harness:a2026
```

Verify:

```sh
./verify-harness.sh ghcr.io/ets-log736/harness:a2026
```

## Build locally

```sh
podman build -f Containerfile \
  -t localhost/ets-log736/toolchain:a2026 .

podman build -f Containerfile.harness \
  -t ghcr.io/ets-log736/harness:a2026 .
```

## Publication and Versioned Releases

- **Versioned v2 release (recommended for new semesters/deployments):** see
  [releases/v2/README.md](releases/v2/README.md) and the manual
  `workflow_dispatch` workflow in `.github/workflows/release-images.yml`.
  Release tags are supplied explicitly (for example `h2027` or `v2`) and
  historical `:a2026` tags are protected against overwriting.
- **Historical A2026 recipes:** top-level `Containerfile`,
  `Containerfile.harness`, and `harness/` are preserved intact for historical
  A2026 provenance. `.github/workflows/publish-toolchain.yml` fails closed on
  manual dispatch and no longer publishes `:a2026` on push to `main`. Do not
  overwrite `:a2026`.
- **Stage 6 promotion (`stage6/`):** `stage6/` retains only documentation
  pointing to `releases/v2/`, which is now the single canonical v2
  implementation (exact historical Stage 6 candidate files remain preserved in
  Git history at commit `ce62a2275`).

Both GHCR packages should be configured as public if students pull them
from a registry, or instructors can build locally and transfer immutable image
IDs offline.

Hidden scenarios, grading logic, and evaluator secrets are not included in
either image.


## Lab 2

The public harness also contains `raft_client.py`, used by the Lab 2 public Raft scenarios.

## Lab 3

The public harness also contains `counter_client.py`, used by the Lab 3 public
quorum, PN-Counter and eventual-consistency scenarios.
