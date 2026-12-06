# Infrastructure candidate de l'étape 6 (promue vers `releases/v2/`)

> **Note :** L'implémentation et les tests du harnais de l'étape 6 ont été promus vers
> [../releases/v2/](../releases/v2/) en tant qu'unique chemin canonique de publication v2.
> Pour éviter de maintenir des sources dupliquées pour le harnais, les fichiers en double sous
> `stage6/` ont été retirés ; les artefacts exacts du candidat historique de l'étape 6 restent
> préservés au commit Git `ce62a2275`.

Exécutez `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s releases/v2 -v`
ou `./releases/v2/verify.sh` depuis la racine de ce dépôt.

`Containerfile.toolchain` est une surcouche hors ligne facultative destinée à une distribution
Go Linux/amd64 d'un fournisseur explicitement approuvée. Placez-la dans un contexte de
construction natif privé avec l'archive approuvée nommée `go.tar.gz`. L'opérateur doit
obtenir indépendamment son condensé SHA-256 de confiance et sa version exacte ; la
construction vérifie les deux valeurs, ne télécharge jamais de chaîne d'outils et configure
les variables d'environnement Go hors ligne. Cela ne fournit pas les dépendances manquantes
et ne prouve pas que les soumissions compilent avec succès. Conservez tout artefact à
l'extérieur de l'arborescence source suivie. Les bases et étiquettes d'images existantes ne
sont pas modifiées. La machine virtuelle publique distincte doit également disposer d'une
version Go compatible approuvée et réussir les vérifications préalables de version minimale
sur le nœud d'exécution public.

L'étiquette d'image `org.ets-log736.lab2-clock=monotonic-v1` active l'horloge monotone
partagée de l'évaluateur privé du laboratoire 2. Le routeur transmet le trafic sans panne
jusqu'à ce que l'hôte publie atomiquement l'époque après la disponibilité TCP de tous les
points de terminaison. Le routeur et le client lisent le même répertoire en lecture seule,
confirment l'époque avant son déclenchement et enregistrent les observations temporelles.
Ni les nœuds étudiants ni le contenu des scénarios ne sont modifiés. Sans cet argument
d'horloge facultatif, le routeur et le client conservent leurs horloges autonomes fondées
sur le démarrage (par ex. les exécuteurs publics figés), sans aucune garantie de synchronisation.
