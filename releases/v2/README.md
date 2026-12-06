# Images d'infrastructure LOG736 v2

Ce répertoire contient les recettes et les tests unitaires canoniques uniques de la
version publiée v2 pour le harnais public LOG736 (`fault_router.py`, `raft_client.py`,
`scenario_clock.py`), accompagnés des services partagés de base `harness/clock_service.py` et
`harness/counter_client.py` ainsi que de `Containerfile.toolchain.base`. Il officialise
l'horloge de scénario synchronisée du laboratoire 2 (`org.ets-log736.lab2-clock="monotonic-v1"`),
la compatibilité documentée du client Raft (`client_response` et `client_command_response`) et
les permissions `0644` indépendantes de l'umask pour l'UID non privilégié `65532:65532`.

## Construction locale

```sh
# Standalone build under a custom registry/owner/tag (never a2026 or latest):
IMAGE_REGISTRY=localhost IMAGE_OWNER=myorg IMAGE_TAG=v2 ./build.sh standalone

# Or offline overlay onto an approved immutable local harness image ID:
BASE_HARNESS=sha256:... IMAGE_TAG=v2-local ./build.sh overlay
```

`build.sh` effectue la construction depuis le contexte racine du dépôt afin que les fichiers
partagés de `harness/` et les recettes historiques A2026 conservent une source unique.

## Vérification

```sh
./verify.sh
# Or with built image references:
./verify.sh localhost/myorg/harness:v2 localhost/myorg/toolchain:v2
```

## Surcouche hors ligne de la chaîne d'outils Go (`Containerfile.toolchain`)

`Containerfile.toolchain` construit une surcouche hors ligne lorsqu'un instructeur
fournit une archive `go.tar.gz` explicitement vérifiée dans un contexte de
construction natif privé, avec les arguments de construction `GO_SHA256` et `GO_VERSION`.
Cette recette n'effectue jamais de téléchargement depuis le réseau.
