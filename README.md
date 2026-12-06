# Images LOG736

Images publiques de conteneurs utilisées par l'infrastructure des laboratoires LOG736.

Depuis la version **v3**, les deux images reposent sur **Ubuntu 26.04 LTS** (`docker.io/library/ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd`) et sont fournies uniquement à partir de paquets officiels de la distribution, sans surcouche Go ni overlay de harnais au moment de l'exécution.

> La documentation Markdown est rédigée en français canadien, tandis que le code source et les commentaires techniques demeurent en anglais.

## Chaîne d'outils (`toolchain` v3)

```text
ghcr.io/ets-log736/toolchain:v3
```

Contenu (paquets Ubuntu 26.04 LTS) :

- C et C++ (`gcc`, `g++` 15, `make` 4.4)
- Go (`golang-go` 1.26, `GOTOOLCHAIN=local`)
- Java (`openjdk-25-jdk-headless`)
- Node.js et npm (`nodejs` 22 LTS, `npm`)
- Python 3 (`python3` 3.14, `python3-pip`, `python3-venv`, `python3-pytest` 9)
- Utilitaires réseau et diagnostic (`git`, `iproute2`, `iputils-ping`, `netcat-openbsd`, `curl`)

Vérification locale hors ligne :

```sh
./verify-toolchain.sh <TOOLCHAIN_IMAGE>
```

## Harnais public (`harness` v3)

```text
ghcr.io/ets-log736/harness:v3
```

Contient les services publics d'infrastructure communs aux trois laboratoires (`/opt/log736/`, UID non privilégié `65532:65532`) et inclut nativement l'étiquette `org.ets-log736.lab2-clock="monotonic-v1"` :

- `clock_service.py` : horloge logique simulée (Lab 1) ;
- `scenario_clock.py` : synchronisation d'époque monotone partagée (Lab 2) ;
- `fault_router.py` : routeur de pannes et partitions NDJSON (Labs 2 et 3) ;
- `raft_client.py` : client de charge Raft (Lab 2) ;
- `counter_client.py` : client de charge PN-Counter (Lab 3).

Vérification locale (tests unitaires + image) :

```sh
./verify-harness.sh <HARNESS_IMAGE>
```

## Construction locale

```sh
podman build -f Containerfile -t localhost/log736/toolchain:v3-local .
podman build -f Containerfile.harness -t localhost/log736/harness:v3-local .
```

## Publication versionnée et protection historique

- Le flux manuel `.github/workflows/release-images.yml` exécute les tests unitaires (`tests/`), construit localement et valide les deux images avant publication.
- Les étiquettes historiques `:a2026`, `:v2` et `:latest` sont protégées contre tout écrasement afin de préserver la reproductibilité et le retour arrière rapide vers **v2** (Ubuntu 24.04 LTS), également archivé sous l'étiquette Git `archive/v2-baseline` (et `archive/a2026-baseline`).

Les scénarios cachés, la logique d'évaluation privée et les secrets ne sont inclus dans aucune des deux images.
