# Images LOG736

Images publiques de conteneurs utilisées par l'infrastructure des laboratoires LOG736.

Les deux images reposent sur Ubuntu 24.04.

> La documentation Markdown est rédigée en français canadien, tandis que le code source et les commentaires techniques demeurent en anglais (voir `log736-evaluator/README.md#convention-linguistique`).

## Chaîne d'outils (`toolchain`)

```text
ghcr.io/ets-log736/toolchain:a2026
```

Contenu :

- C et C++ (`gcc`, `g++`, `make`)
- Go
- Java 21
- Python 3
- Node.js et npm
- Git et outils Unix de base

Téléchargement :

```sh
podman pull ghcr.io/ets-log736/toolchain:a2026
```

Vérification :

```sh
./verify-toolchain.sh ghcr.io/ets-log736/toolchain:a2026
```

## Harnais public (`harness`)

```text
ghcr.io/ets-log736/harness:a2026
```

Contient les services publics d'infrastructure du laboratoire 1 :

- horloge locale simulée ;
- routeur de pannes NDJSON.

Téléchargement :

```sh
podman pull ghcr.io/ets-log736/harness:a2026
```

Vérification :

```sh
./verify-harness.sh ghcr.io/ets-log736/harness:a2026
```

## Construction locale

```sh
podman build -f Containerfile \
  -t localhost/ets-log736/toolchain:a2026 .

podman build -f Containerfile.harness \
  -t ghcr.io/ets-log736/harness:a2026 .
```

## Publication et versions publiées

- **Publication versionnée v2 (recommandée pour les nouvelles sessions et déploiements) :** consultez
  [releases/v2/README.md](releases/v2/README.md) et le flux de travail manuel
  `workflow_dispatch` dans `.github/workflows/release-images.yml`.
  Les étiquettes de version sont fournies explicitement (par exemple `h2027` ou `v2`) et
  les étiquettes historiques `:a2026` sont protégées contre tout écrasement.
- **Recettes historiques A2026 :** les fichiers à la racine `Containerfile`,
  `Containerfile.harness` et `harness/` sont préservés intacts pour assurer la
  provenance historique A2026. `.github/workflows/publish-toolchain.yml` échoue
  de manière sécuritaire lors d'un déclenchement manuel et ne publie plus `:a2026`
  lors d'une poussée sur `main`. N'écrasez jamais `:a2026`.
- **Promotion de l'étape 6 (`stage6/`) :** `stage6/` ne conserve que la
  documentation pointant vers `releases/v2/`, qui constitue désormais
  l'unique implémentation canonique v2 (les fichiers exacts du candidat
  historique de l'étape 6 demeurent préservés dans l'historique Git au commit `ce62a2275`).

Les deux paquets GHCR doivent être configurés comme publics si les étudiants les
téléchargent depuis un registre ; les instructeurs peuvent également les construire
localement et transférer hors ligne des identifiants d'images immuables.

Les scénarios cachés, la logique de notation et les secrets de l'évaluateur ne sont
inclus dans aucune des deux images.

## Laboratoire 2

Le harnais public contient également `raft_client.py`, utilisé par les scénarios Raft publics du laboratoire 2.

## Laboratoire 3

Le harnais public contient également `counter_client.py`, utilisé par les scénarios publics
de quorums, de PN-Counter et de cohérence éventuelle du laboratoire 3.
