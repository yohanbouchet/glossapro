# GlossaPro – pipeline CI/CD de démonstration

[![pipeline](https://github.com/yohanbouchet/glossapro/actions/workflows/pipeline.yml/badge.svg?branch=main)](https://github.com/yohanbouchet/glossapro/actions/workflows/pipeline.yml)

Ce dépôt contient un pipeline CI/CD qui fonctionne, et un petit service
pour l'essayer. Il sert de base de travail aux équipes de GlossaPro.

**CI/CD** veut dire *Continuous Integration / Continuous Delivery* : à
chaque changement, des contrôles automatiques vérifient le code, puis le
préparent pour la production.

Ce guide s'adresse à une personne qui arrive dans l'équipe. Aucune
connaissance d'Ansible ou de GitHub Actions n'est nécessaire pour les
sections 1 à 4.

| Je veux… | Section |
|---|---|
| Comprendre le pipeline | [1](#1-comprendre-en-deux-minutes) |
| Lancer le service sur mon poste | [2](#2-lancer-le-service-sur-son-poste) |
| Proposer ma première modification | [3](#3-proposer-une-première-modification) |
| Comprendre pourquoi un job est rouge | [4](#4-comprendre-un-job-rouge) |
| Suivre une version jusqu'en production | [5](#5-de-la-fusion-à-la-production) |
| Savoir ce que contient chaque dossier | [6](#6-trouver-son-chemin-dans-le-dépôt) |
| Reprendre ce pipeline sur GitLab | [7](#7-passer-de-github-à-gitlab) |

## 1. Comprendre en deux minutes

Le service enregistre et relit des traductions dans une base PostgreSQL,
avec une petite page web. Il imite le moteur de traduction de GlossaFlow
(GSF-BACK-002), en beaucoup plus simple. Le plus important ici est le chemin
que suit chaque changement :

```mermaid
flowchart TB
  DEV(["Développeur"])
  subgraph CTRL["1 · Contrôles, en parallèle"]
    direction LR
    SEC["secrets<br/>gitleaks"]
    DEP["dependencies<br/>Trivy"]
    WOR["workflow<br/>actionlint, zizmor,<br/>ShellCheck"]
    INF["infrastructure<br/>ansible-lint"]
    TES["tests<br/>Ruff, pytest"]
  end
  subgraph FAB["2 · Fabrication et essai"]
    direction LR
    QUA["quality<br/>SonarQube"]
    BUI["build<br/>uv"]
    INT["integration<br/>Ansible, pytest,<br/>Playwright,<br/>axe-core"]
  end
  MER{{"Fusion dans<br/>la main branch"}}
  subgraph LIV["3 · Livraison"]
    direction LR
    PUB["publish<br/>GitHub Release"]
    ACC{{"Accord d'une<br/>personne"}}
    PRO["production<br/>Ansible, PostgreSQL"]
  end
  DEV -- "pull request" --> CTRL
  CTRL --> FAB
  BUI -- "paquet" --> INT
  FAB -- "tout est vert" --> MER
  MER --> LIV
  PUB --> ACC --> PRO
  classDef default fill:#ffffff,stroke:#374151,color:#1f2937
  classDef humain fill:#fef3c7,stroke:#92400e,stroke-width:2px,color:#1f2937
  class DEV,MER,ACC humain
  style CTRL fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style FAB fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style LIV fill:#f9fafb,stroke:#6b7280,color:#1f2937
```

**Légende.** Fond jaune, cadre brun épais : une personne agit ou décide.
Fond blanc : un job automatique, avec ses outils.

**Description du schéma.** Un développeur ouvre une pull request. Cinq
contrôles démarrent ensemble : secrets, dépendances, fichiers du pipeline,
fichiers Ansible, tests. Ensuite, SonarQube juge la qualité, le paquet est
fabriqué, puis installé avec une vraie base sur une machine jetable. Un
robot y utilise la page web dans un navigateur et contrôle son
accessibilité. Si tout est vert, la pull request peut être fusionnée. Après
la fusion, les mêmes contrôles repassent, la version est publiée, et elle
attend l'accord d'une personne avant d'être installée en production.

Trois règles expliquent presque tout :

- **Un seul build.** Le paquet testé est exactement celui installé en
  production.
- **Rouge veut dire stop.** Un seul contrôle en échec bloque la fusion.
- **Une personne décide de la production.** Le reste est automatique.

## 2. Lancer le service sur son poste

**Outils nécessaires** : Git,
[uv](https://docs.astral.sh/uv/getting-started/installation/) (il installe
Python et les bibliothèques) et
[Docker](https://docs.docker.com/get-started/get-docker/). Les commandes
sont prévues pour Linux, macOS ou WSL.

1. Copier le dépôt et installer les bibliothèques :

   ```bash
   git clone https://github.com/yohanbouchet/glossapro.git
   cd glossapro/app
   uv sync
   ```

2. Lancer les tests. Résultat attendu : `15 passed`.

   ```bash
   uv run pytest
   ```

3. Démarrer une base de données d'essai, puis créer la table :

   ```bash
   docker run --detach --name translation-db \
     --publish 127.0.0.1:5432:5432 \
     --env POSTGRES_PASSWORD=local --env POSTGRES_DB=translation postgres:18
   sleep 10
   docker exec --interactive translation-db \
     psql --username postgres --dbname translation < database/schema.sql
   ```

   Le mot de passe `local` ne sert que sur votre poste. Si Docker répond que
   le nom `translation-db` est déjà pris, supprimer l'ancienne base (étape 7),
   puis recommencer cette étape.

4. Démarrer le service. Il occupe ce terminal ; `Ctrl+C` l'arrête.

   ```bash
   export DATABASE_URL=postgresql://postgres:local@127.0.0.1/translation
   uv run flask --app translation_service.app run --port 8080
   ```

5. Ouvrir la page <http://127.0.0.1:8080> dans un navigateur : enregistrer
   une traduction, puis la chercher.

6. Les autres programmes utilisent l'API. Dans un **second terminal**,
   faire la même chose avec elle :

   ```bash
   curl http://127.0.0.1:8080/translations \
     --json '{"source":"en","target":"fr","text":"hello","translation":"bonjour"}'
   curl "http://127.0.0.1:8080/translations?source=en&target=fr&text=hello"
   ```

   Résultat attendu : `{"status":"saved"}`, puis
   `{"translation":"bonjour"}`.

7. Pour finir, supprimer la base d'essai :

   ```bash
   docker rm --force translation-db
   ```

## 3. Proposer une première modification

Personne ne modifie la main branch directement : GitHub le refuse. Tout
passe par une pull request.

1. Créer une branch, avec un nom court :

   ```bash
   git switch --create fix/my-change
   ```

2. Modifier le code **et son test**, puis lancer les contrôles rapides
   depuis le dossier `app` :

   ```bash
   uv run ruff format
   uv run ruff check
   uv run pytest
   ```

3. Enregistrer et envoyer :

   ```bash
   git add --all
   git commit --message "fix(app): describe the change"
   git push --set-upstream origin fix/my-change
   ```

4. Ouvrir la pull request avec le lien affiché par `git push`, puis
   attendre les résultats, en bas de la page.

**Après un changement de la page web**, lancer aussi les tests de bout en
bout : un robot utilise la page dans Chrome, qui doit être installé. Le
service doit être démarré (section 2). Résultat attendu : `6 passed`.

```bash
export SERVICE_URL=http://127.0.0.1:8080
uv run --group e2e pytest tests/e2e --browser-channel chrome
```

**Le début du message compte** : il décide du numéro de version
([Conventional Commits](https://www.conventionalcommits.org/fr/v1.0.0/)).

| Début du message | Quand | Version, depuis 1.4.2 |
|---|---|---|
| `fix:` | Corriger un défaut | 1.4.3 |
| `feat:` | Ajouter une fonction | 1.5.0 |
| `feat!:` | Casser la compatibilité | 2.0.0 |
| `docs:`, `test:`, `ci:`, `build:` | Le reste | Pas de nouvelle version |

## 4. Comprendre un job rouge

**Commencer par les chiffres.** La page de chaque exécution (onglet
**Actions**, puis **Summary**) affiche les résultats : tests réussis,
couverture du code, verdict de SonarQube, défauts d'accessibilité.

Ensuite, cliquer sur le job, puis ouvrir l'étape marquée d'une croix et lire
**les dernières lignes**. Corriger, refaire un commit et un push : les
contrôles repartent tout seuls.

| Job rouge | Cause fréquente | Que faire |
|---|---|---|
| `secrets` | Un mot de passe ou une clé est dans un commit | **Prévenir l'équipe plateforme tout de suite** : le secret doit être changé. L'effacer ne suffit pas, il reste dans l'historique |
| `tests` | Format, règle de code ou test en échec | `uv run ruff format`, `uv run ruff check`, `uv run pytest` |
| `dependencies` | Une bibliothèque a une faille critique | `uv lock --upgrade-package NOM`, puis relancer les tests |
| `workflow` | Erreur dans un fichier du pipeline ou un script | Lire la ligne indiquée ; demander une relecture |
| `infrastructure` | Règle Ansible non respectée | Lancer le contrôle sur son poste : voir juste après ce tableau |
| `quality` | Alerte de SonarQube, ou moins de 80 % du code testé | La liste est à la fin du job, sous « Issues to fix » |
| `build` | `uv.lock` ne correspond plus à `pyproject.toml` | `uv lock`, puis ajouter le fichier au commit |
| `integration` | Le service ne marche pas avec sa vraie base | Ouvrir l'étape « Show the logs of the service » |
| `integration`, étape « end-to-end and accessibility » | La page ne fait plus ce qui est prévu, ou exclut certaines personnes | Le message cite la règle et l'élément en cause : champ sans étiquette, texte trop pâle… |
| `production` | La nouvelle version a échoué ; l'ancienne a été remise | Prévenir l'équipe plateforme et corriger par une nouvelle pull request |

Contrôler les fichiers Ansible sur son poste, depuis la racine du dépôt :

```bash
cd infrastructure
uv run ansible-galaxy collection install --requirements-file requirements.yml
uv run ansible-lint
```

Un job peut aussi échouer sans que le code soit en cause, par exemple si un
site de téléchargement ne répond pas. Dans ce cas seulement, utiliser
**Re-run failed jobs**. Attention : ce bouton rejoue le **même** commit ;
pour tester une correction, il faut un push.

## 5. De la fusion à la production

1. **Fusion.** Les contrôles repassent sur la main branch.
2. **Version.** Le pipeline calcule le numéro d'après les messages de
   commit, puis publie le paquet dans les
   [releases](https://github.com/yohanbouchet/glossapro/releases), marqué
   « Pre-release » : testé, mais pas encore en production.
3. **Accord.** Le job `production` attend. Une personne autorisée ouvre
   l'exécution, clique sur **Review deployments**, puis approuve.
4. **Installation.** Ansible sauvegarde la base, installe la version et
   lance les smoke tests : le service répond-il, dans la bonne version,
   avec sa base ?
5. **Si un test échoue : rollback.** La version précédente est remise
   automatiquement et le job reste rouge, pour que l'équipe cherche la
   cause.

Le rollback remet le programme, **pas les données**. Une modification de
`app/database/schema.sql` doit donc rester compatible avec la version
précédente : ajouter d'abord, supprimer dans une version suivante.

**Les secrets.** Aucun mot de passe n'est écrit dans ce dépôt. Celui de la
production est dans GitHub (environnement `production`, secret
`TRANSLATION_DB_PASSWORD`) : seul le job `production` peut le lire. Celui
de l'intégration est tiré au hasard à chaque exécution.

**Chaque lundi**, le pipeline se relance tout seul : recherche de nouvelles
failles, y compris dans la version en production, et test de restore.
[Dependabot](.github/dependabot.yml) propose les mises à jour des
bibliothèques. Les autres versions se changent à la main : `uv`, Trivy,
gitleaks, zizmor et actionlint dans `pipeline.yml`, SonarQube dans
`scripts/quality-gate.sh`, la collection Ansible dans
`infrastructure/requirements.yml`.

## 6. Trouver son chemin dans le dépôt

```text
.github/workflows/pipeline.yml   le pipeline, job par job
app/                             le service
├── src/translation_service/     son code, et sa page web (templates, static)
├── database/schema.sql          sa table
├── tests/unit/                  tests rapides, sans base
├── tests/integration/           tests de l'API installée
├── tests/e2e/                   tests de la page dans un navigateur
└── uv.lock                      versions exactes des bibliothèques
infrastructure/                  les serveurs, décrits avec Ansible
├── inventories/                 liste des serveurs, un dossier par environnement
├── playbooks/                   site (préparer), deploy (installer),
│                                restore_test (vérifier les backups)
└── roles/                       postgresql et python_app
scripts/                         étapes longues du pipeline, lançables en local
docs/                            rapport d'analyse, document technique,
                                 proposition de processus DevOps
```

Chaque fichier commence par un commentaire : son rôle, ce qu'il utilise et
qui l'utilise.

**Ansible en trois mots.** Un *inventaire* liste les serveurs. Un *rôle*
est une recette, par exemple « installer PostgreSQL ». Un *playbook* dit
quelles recettes appliquer à quels serveurs. Relancer un playbook ne change
rien si tout est déjà en place.

## 7. Passer de GitHub à GitLab

GlossaPro utilise déjà GitLab : c'est l'outil retenu pour la transformation.
Cette démonstration est sur GitHub, mais **l'essentiel ne change pas** : les
dossiers `app/`, `infrastructure/` et `scripts/` se reprennent tels quels,
sauf une étape de `scripts/quality-gate.sh`, inutile avec un serveur
SonarQube permanent. Seul le fichier du pipeline est à traduire.

| Ici, sur GitHub | Chez GlossaPro, sur GitLab |
|---|---|
| `.github/workflows/pipeline.yml` | `.gitlab-ci.yml`, avec les modèles de `ci-components` |
| Pull request, règle `protect-main` | Merge request, main branch protégée |
| `needs` | [`needs`](https://docs.gitlab.com/ci/yaml/#needs) |
| Machine jetable de GitHub | Runner `INT-RUN`, puis serveurs d'intégration |
| Job `production` avec **Review deployments** | Job manuel sur la main branch protégée, exécuté par le runner protégé `INT-ANS` |
| `concurrency` | [`resource_group`](https://docs.gitlab.com/ci/resource_groups/) |
| Secret d'un environnement | [Variable protégée et masquée](https://docs.gitlab.com/ci/variables/), puis OpenBao |
| GitHub Release | Registry de paquets de GitLab |
| SonarQube temporaire | Serveur permanent `INT-SON` |
| Exécution du lundi (`schedule`) | [Pipeline planifié](https://docs.gitlab.com/ci/pipelines/schedules/) |
| Dependabot | Renovate |
| Tableaux de résultats sur la page de l'exécution | [Rapports de tests](https://docs.gitlab.com/ci/testing/unit_test_reports/) de GitLab, avec l'option `--junitxml` de pytest |

Un exemple de `.gitlab-ci.yml` se trouve dans le
[document technique](docs/02-document-technique.md), annexe C.3.

## 8. Limites de cette démonstration

- **Les serveurs sont des machines jetables.** Elles sont créées pour un job
  puis supprimées : aucun service n'est en ligne en permanence.
- **Un seul service est couvert.** Les interfaces Angular et React, les
  services Java et Node.js et MongoDB suivront les mêmes étapes, avec leurs
  propres outils.
- **Un outil ne suffit pas pour l'accessibilité.** axe-core trouve une
  partie des défauts seulement ; un audit humain reste nécessaire.
- **La page n'a pas de connexion.** Toute personne qui atteint le service peut
  lire et écrire des traductions. Il n'est donc ouvert que sur la machine
  elle-même. Un vrai service doit d'abord vérifier le compte et les droits de
  chaque client.
- **Pas de load test** (test de charge). Une machine jetable ne dit rien des
  vrais serveurs. Il est prévu pour GlossaPro au jalon J3.
- **Le backup est simple** : une copie avant chaque installation. GlossaPro aura
  en plus des backups continus, sur un autre serveur.

## 9. Les documents du projet

1. [Rapport d'analyse](docs/01-rapport-analyse.md) : l'existant, les besoins
   et la comparaison des solutions.
2. [Document technique](docs/02-document-technique.md) : l'architecture, le
   pipeline cible, le plan et la sécurité.
3. [Proposition de processus DevOps](docs/03-proposition-processus-devops.md) :
   l'organisation, la migration et les bonnes pratiques.

Projet 9 du Master Expert DevOps d'OpenClassrooms. GlossaPro est une
entreprise fictive.

Documents et code rédigés par l'IA, relus et approuvés par Yohan Bouchet.
