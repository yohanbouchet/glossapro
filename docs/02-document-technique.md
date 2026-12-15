# Document technique

GlossaPro — transformation DevOps · Brouillon

## 1. Introduction

<!-- Consigne du modèle : contexte technique du document et objectifs ;
périmètre couvert ; public cible (équipes DevOps) ; lien avec le rapport
d'analyse, dont ce document est la déclinaison technique. À rédiger en
dernier. -->

## 2. Architecture IaC et structure de normalisation

<!-- Consigne du modèle : choix d'outillage IaC et justification ;
structure des dépôts et organisation des fichiers de configuration ;
principes de normalisation (nommage, versioning, modularité) ; schéma
d'architecture global (composants, interactions, flux). -->

### 2.1 Outillage retenu

Infrastructure as Code (IaC) : les serveurs sont décrits dans des
fichiers versionnés, relus et testés comme du code. Les outils ont été
comparés dans le rapport d'analyse (section 4.7).

| Outil | Rôle | À partir de | Pourquoi |
|---|---|---|---|
| Ansible | Configurer les serveurs et installer les applications | J0 pour les scripts, J2 pour tous les serveurs | Déjà en place ; sans agent à installer sur les serveurs ; idempotent |
| OpenTofu | Créer les machines et les réseaux par API | J4 | Utile seulement si l'hyperviseur ou le cloud se pilote par API |

**Idempotent** veut dire que relancer la même opération ne change rien si
le serveur est déjà dans l'état voulu
([glossaire Ansible](https://docs.ansible.com/ansible/latest/reference_appendices/glossary.html)).
C'est ce qui permet de relancer un playbook sans risque après un échec.

### 2.2 Structure des dépôts

Un dépôt par application, un dépôt pour l'infrastructure et un dépôt pour
les modèles de pipeline. Chaque équipe garde la main sur son code, et les
règles communes ne sont écrites qu'une fois.

```text
glossapro/                      groupe GitLab
├── glossalearn/
│   ├── front                   Angular (GSL-FRONT-001), pilote
│   ├── back                    Java Spring Boot (GSL-BACK-001)
│   └── exercises               Python Flask (GSL-BACK-002)
├── glossaflow/
│   ├── front                   React (GSF-FRONT-001)
│   ├── back                    Node.js (GSF-BACK-001)
│   └── translation             Python TensorFlow (GSF-BACK-002)
└── platform/
    ├── infrastructure          Ansible, puis OpenTofu
    └── ci-components           modèles de pipeline partagés
```

Les modèles de pipeline utilisent les
[CI/CD components](https://docs.gitlab.com/ci/components/) de GitLab,
disponibles dans l'édition gratuite. Le dépôt `infrastructure` suit
l'organisation conseillée par
[Ansible](https://docs.ansible.com/projects/ansible/latest/tips_tricks/sample_setup.html) :

```text
infrastructure/
├── inventories/
│   ├── integration/            hosts.yml, group_vars/
│   └── production/             hosts.yml, group_vars/
├── playbooks/
│   ├── site.yml                configure tous les serveurs
│   └── deploy.yml              installe une version d'une application
├── roles/
│   ├── common/                 comptes, SSH, mises à jour, agents
│   ├── frontend/  java_app/  node_app/  python_app/
│   ├── postgresql/  mongodb/  backup/
│   └── monitoring/  load_balancer/
├── requirements.yml            collections Ansible, versions fixées
└── .gitlab-ci.yml              contrôles du dépôt
```

Les deux environnements utilisent **les mêmes rôles** ; seules changent
les variables de `inventories/`. Une différence entre intégration et
production est donc toujours visible dans un fichier.

### 2.3 Principes de normalisation

| Sujet | Règle | Exemple |
|---|---|---|
| Nom des machines | Garder la convention actuelle : zone ou application, rôle, numéro | `GSL-FRONT-002` pour un deuxième exemplaire |
| Machines d'intégration | Préfixe `STG`, car `INT` désigne déjà les outils DevOps | `STG-GSL-FRONT-001` |
| Dépôts, rôles, variables | Anglais, minuscules | `java_app`, `backup_retention_days` |
| Branches | Une main branch protégée et des branches courtes | `feat/JIRA-123-search` |
| Commits | [Conventional Commits](https://www.conventionalcommits.org/fr/v1.0.0/) | `fix(search): …` |
| Versions | [SemVer](https://semver.org/lang/fr/) : majeure, mineure, correctif | `2.4.1` |
| Outils et images de la CI | Version fixée, et digest pour les outils de sécurité | Jamais `latest` |
| Secrets | Jamais dans Git (section 5) | Variable protégée et masquée |

**Modularité.** Chaque application a son dépôt, son pipeline et sa
version : on peut en livrer une sans toucher aux autres. Un rôle Ansible
ne fait qu'une chose et se règle par des variables. Ajouter un service
revient à créer son dépôt, appeler les modèles de pipeline et ajouter sa
machine à l'inventaire.

**Contrôles du dépôt `infrastructure`.** À chaque merge request :
gitleaks (secrets), ansible-lint (bonnes pratiques), Trivy (erreurs de
configuration), puis exécution à blanc sur l'intégration (`--check
--diff`), qui montre les changements sans les appliquer.

### 2.4 Architecture cible

Le schéma reprend la représentation de la cartographie actuelle (rapport,
section 2.5). L'état visé est celui de la fin de J3.

```mermaid
flowchart TB
  USERS(["Utilisateurs"])
  subgraph PROD["Production"]
    LB["WFR-001 et WFR-002<br/>API gateway doublée<br/>adresse IP virtuelle"]
    subgraph GSF["GlossaFlow · traduction"]
      GSFF["GSF-FRONT-001 et 002<br/>React"]
      GSFB1["GSF-BACK-001 et 003<br/>Node.js"]
      GSFB2["GSF-BACK-002 et 004<br/>Python · TensorFlow"]
      GSFDB[("GSF-DB-001 et 002<br/>PostgreSQL répliqué")]
    end
    subgraph GSL["GlossaLearn · apprentissage"]
      GSLF["GSL-FRONT-001 et 002<br/>Angular"]
      GSLB1["GSL-BACK-001 et 003<br/>Java · Spring Boot"]
      GSLB2["GSL-BACK-002 et 004<br/>Python · Flask"]
      GSLDB[("GSL-DB-001 à 003<br/>MongoDB replica set")]
      GSLR[("GSL-RED-001<br/>Valkey")]
    end
  end
  subgraph STG["Intégration"]
    STGA["STG-*<br/>mêmes rôles Ansible<br/>un exemplaire par service"]
  end
  subgraph TOOLS["Outils DevOps"]
    GIT["INT-GIT · GitLab<br/>code, CI, registries"]
    RUN["INT-RUN · runner<br/>build et tests"]
    SON["INT-SON · SonarQube"]
    ANS["INT-ANS · runner protégé<br/>Ansible"]
    MON["INT-MON · Prometheus<br/>Grafana · Loki"]
    BAK["INT-BAK · dépôt de backups"]
  end
  OFF[("Copie chiffrée hors ligne<br/>autre site")]
  USERS --> LB
  LB --> GSFF
  LB --> GSLF
  GSFF --> GSFB1 --> GSFB2
  GSFB1 --> GSFDB
  GSFB2 --> GSFDB
  GSLF --> GSLB1 --> GSLB2
  GSLB1 --> GSLDB
  GSLB2 --> GSLDB
  GSLB2 --> GSLR
  RUN -- "récupère les jobs" --> GIT
  RUN --> SON
  ANS -- "récupère les jobs et paquets" --> GIT
  ANS -- "deployment automatique" --> STGA
  ANS -- "release déclenchée<br/>par une personne" --> PROD
  PROD -- "métriques et logs" --> MON
  PROD -- "backups" --> BAK
  BAK --> OFF
  classDef default fill:#ffffff,stroke:#374151,color:#1f2937
  classDef nouveau fill:#dcfce7,stroke:#166534,stroke-width:2px,color:#1f2937
  class LB,STGA,RUN,SON,MON,BAK,OFF nouveau
  style PROD fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style GSF fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style GSL fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style STG fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style TOOLS fill:#f9fafb,stroke:#6b7280,color:#1f2937
```

**Légende.** Fond vert, cadre vert épais : élément nouveau, ou absent de
l'inventaire actuel. Fond blanc : élément existant ; « 001 et 002 »
signale un deuxième exemplaire à créer. Jenkins (INT-JEN) et Artifactory
(INT-ART) n'apparaissent plus : ils sont arrêtés en J3.

**Description du schéma.** Les utilisateurs passent par une API gateway
doublée. Chaque application garde ses services actuels, en deux
exemplaires. GitLab porte le code, les pipelines et les paquets. Un
premier runner construit et teste ; un second, protégé, est le seul à
pouvoir modifier les serveurs avec Ansible. Les métriques et les logs
vont vers le monitoring, les backups vers un serveur dédié, puis vers une
copie hors ligne.

**Points de défaillance traités.**

| Point faible actuel | Réponse | Jalon |
|---|---|---|
| API gateway en un seul exemplaire | Deux exemplaires et une adresse IP virtuelle (Keepalived). Si la gateway actuelle ne sait pas répartir la charge, HAProxy est proposé devant les services | J3 |
| Services en un seul exemplaire | Deux exemplaires, sur deux serveurs physiques différents | J3 |
| Bases de données en un seul exemplaire | PostgreSQL répliqué ; MongoDB en replica set de trois membres | J3 |
| Cache de GlossaLearn en un seul exemplaire | Accepté : sa panne interrompt les notifications, pas l'application (effet exact à confirmer) | — |
| Aucun backup décrit | pgBackRest et mongodump, règle 3-2-1, sur un autre serveur physique que les bases | J1 |
| Panne découverte trop tard | Alertes sur les services, les backups et les disques | J1 |
| GitLab, dont dépend toute livraison | Backup de GitLab, y compris ses fichiers `gitlab-secrets.json` et `gitlab.rb`, et test de restore | J1 |

Le dernier point est la contrepartie du regroupement sur GitLab : moins
d'outils à relier, mais une panne de GitLab bloque toutes les livraisons.
La documentation de GitLab demande de sauvegarder ces deux fichiers à
part ([GitLab,
backup](https://docs.gitlab.com/administration/backup_restore/backup_gitlab/)).

**À vérifier avant J3.** La capacité des 4 serveurs physiques n'est pas
documentée. Doubler les services n'est possible que si elle suffit ;
l'arrêt de Jenkins et d'Artifactory libère 8 vCPU, 32 Go de mémoire et
300 Go de disque. Deux exemplaires sur la même machine physique ne
protégeraient pas d'une panne de celle-ci.

### 2.5 Flux réseau et protocoles

| De | Vers | Protocole | Usage |
|---|---|---|---|
| Utilisateurs | API gateway | HTTPS | Seule entrée depuis Internet |
| Interfaces, services | Services | API REST en HTTPS | Échanges applicatifs |
| Services | Bases de données | Protocole de la base, chiffré par TLS | Lecture et écriture |
| Runners | GitLab | HTTPS | Le runner va chercher ses jobs : aucun port à ouvrir vers lui |
| Runner protégé | Serveurs | SSH par clé | Ansible, depuis cette seule machine |
| Serveurs (Grafana Alloy) | Prometheus et Loki | HTTPS | Envoi des métriques système et des logs, par un seul agent |
| Prometheus | Services | HTTPS | Collecte des métriques des applications |
| Bases de données | Serveur de backup | SSH ou TLS | Backups et archives |

Tout flux absent de ce tableau est bloqué par défaut.

**Monitoring.** Grafana Alloy (Apache-2.0) remplace deux agents :
node_exporter pour les métriques, et Promtail pour les logs, qui n'est
plus maintenu depuis le 02/03/2026
([Grafana](https://grafana.com/docs/loki/latest/send-data/promtail/)).
Prometheus conserve 13 mois de métriques au lieu des 15 jours par défaut
([documentation](https://prometheus.io/docs/prometheus/latest/storage/)) :
les SLO se calculent sur 30 jours. Le choix de Prometheus est comparé à
VictoriaMetrics dans le rapport, section 4.5.

## 3. Modélisation du pipeline CI/CD

<!-- Consigne du modèle : diagramme des interactions entre composants (UML,
Mermaid ou équivalent) ; étapes du pipeline et outils associés ; gestion
des dépendances et des environnements ; points d'intégration avec les
solutions existantes. -->

### 3.1 Principes

- **Un seul build.** Le paquet testé en intégration est exactement celui
  installé en production ; seule la configuration change
  ([DORA, deployment automation](https://dora.dev/capabilities/deployment-automation/)).
- **Contrôler tôt.** Les contrôles rapides passent avant la fusion, les
  plus longs juste après, et toujours avant un deployment.
- **Le même chemin pour tous.** Changement courant ou hotfix : mêmes
  étapes, mêmes contrôles.
- **Une personne déclenche la production.** Tout est automatisé, mais la
  release reste une décision humaine.

### 3.2 Interactions entre les composants

```mermaid
sequenceDiagram
  autonumber
  actor Dev as Développeur
  participant Git as GitLab
  participant Run as Runner de build
  participant Son as SonarQube
  participant Ans as Runner protégé (Ansible)
  participant Stg as Intégration
  participant Prd as Production
  Dev->>Git: push et merge request
  Git->>Run: pipeline de merge request
  Run-->>Git: tests, secrets, dépendances
  Note over Dev,Git: Revue par un pair, pipeline vert, fusion
  Git->>Run: pipeline de la main branch
  Run->>Son: analyse du code
  Son-->>Run: quality gate
  Run->>Git: paquet versionné et SBOM
  Git->>Ans: deployment en intégration
  Ans->>Stg: installe le paquet
  Run->>Stg: integration tests et accessibilité
  Note over Dev,Git: Un membre autorisé lance la release
  Git->>Ans: release en production
  Ans->>Prd: installe le même paquet
  Ans->>Prd: smoke tests
  alt smoke tests en échec
    Ans->>Prd: réinstalle la version précédente
  end
  Ans-->>Git: résultat et notification
```

Pour la lisibilité, GitLab est montré comme l'émetteur des jobs ; en
pratique, ce sont les runners qui viennent les chercher.

### 3.3 Étapes et outils

**Pipeline de merge request** : il bloque la fusion en cas d'échec.

| Étape | Outil | Bloquant |
|---|---|---|
| Format et règles de code | ESLint, ou équivalent du langage | Oui |
| Secrets | gitleaks | Oui |
| Unit tests et couverture | Outil de test du langage | Oui |
| Dépendances vulnérables | Trivy | Oui, pour les failles critiques qui ont un correctif |
| Analyse statique de base | GitLab SAST | Non : rapport à lire |
| Build d'essai | Maven, npm, pip | Oui |

**Pipeline de la main branch** : il prépare et livre la version.

| Étape | Outil | Bloquant |
|---|---|---|
| Mêmes contrôles que ci-dessus | — | Oui |
| Analyse du code et quality gate | SonarQube | Oui |
| Build, version et changelog | Outil du langage, Conventional Commits | Oui |
| Publication du paquet et du SBOM | Registry de GitLab, Trivy | Oui |
| Deployment en intégration | Ansible | Oui |
| Integration tests | Tests d'API | Oui |
| Accessibilité | axe-core | Oui, pour les nouvelles erreurs |
| Release en production | Ansible, après un déclenchement manuel | Oui |
| Smoke tests, retour arrière si échec | Ansible | Oui |

**Pipeline planifié**, chaque nuit ou chaque semaine : nouvelles failles
dans les versions déjà livrées (Trivy), secrets dans tout l'historique
(gitleaks), propositions de mise à jour (Renovate) et test de restore.

**Deux limites des éditions gratuites, prises en compte :**

- SonarQube Community Build n'analyse que la main branch, pas les merge
  requests ([documentation
  SonarQube](https://docs.sonarsource.com/sonarqube-community-build/analyzing-source-code/ci-integration/overview)).
  Son quality gate bloque donc après la fusion, mais toujours avant le
  premier deployment.
- L'analyse statique gratuite de GitLab produit un rapport à télécharger,
  sans l'afficher dans la merge request ([GitLab,
  SAST](https://docs.gitlab.com/user/application_security/sast/)). Elle
  informe, elle ne bloque pas.

### 3.4 Ce qui change pour les étapes actuelles

| Étape actuelle | Demain |
|---|---|
| S01, ticket Jira | Inchangé ; le ticket est relié à la merge request |
| S02, code | Inchangé, avec une revue par un pair |
| S03, préparation manuelle de la release (1 h) | Version et changelog créés par le pipeline |
| S04 à S06, build, unit tests, publication (Jenkins, Artifactory) | GitLab CI et registry de GitLab |
| S07, message à l'Integration Team | Supprimé : le pipeline enchaîne |
| S08, deployment manuel en intégration (1 h) | Ansible, automatique |
| S09, integration tests manuels (2 h) | Tests automatisés ; les tests manuels restants diminuent au fil de J2 |
| S10, message à la Production Team, puis cinq approbations | Supprimé : revue selon le risque et pipeline vert |
| S11, release manuelle (1 h) | Ansible, déclenché par une personne |

### 3.5 Dépendances et environnements

**Dépendances.**

- Les versions sont figées par un fichier de verrouillage, versionné avec
  le code : le même commit donne toujours le même build.
- Chaque version livrée a son SBOM (Software Bill of Materials, liste de
  ses composants), au format CycloneDX. Quand une faille est publiée, on
  sait aussitôt quelles versions sont touchées.
- Renovate (AGPL-3.0, auto-hébergé) ouvre une merge request pour chaque
  mise à jour. Elle passe les mêmes contrôles qu'un changement humain.

**Environnements.**

| | Intégration | Production |
|---|---|---|
| Deployment | Automatique après la fusion | Déclenché par une personne |
| Qui peut le lancer | Le pipeline | Les personnes autorisées à fusionner dans la main branch |
| Données | Fictives ou anonymisées, jamais une copie brute de la production | Réelles |
| Configuration | `inventories/integration` | `inventories/production` |
| Horaires | Arrêtée hors des heures de travail | En continu |

Les environnements protégés de GitLab demandent l'édition Premium. Dans
l'édition gratuite, la protection vient de trois réglages : la main
branch protégée, car lancer un job manuel demande le droit d'y fusionner
([GitLab, manual jobs](https://docs.gitlab.com/ci/jobs/job_control/)) ; un
runner réservé aux branches protégées ; et une seule mise à jour à la
fois par environnement
([resource group](https://docs.gitlab.com/ci/resource_groups/)).

**Bases de données.** Un retour arrière réinstalle l'ancienne
application, mais ne remet pas la base dans son état d'avant. Une
migration reste donc compatible avec la version précédente : on ajoute
d'abord, on bascule ensuite, on supprime dans une version ultérieure
([Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)).
Un backup est vérifié avant chaque migration.

### 3.6 Intégration avec l'existant

| Solution existante | Intégration | Fin |
|---|---|---|
| Jira | [Intégration GitLab](https://docs.gitlab.com/integration/jira/), disponible dans l'édition gratuite : le numéro du ticket relie la merge request | Gardé |
| Jenkins | Continue pour les applications non migrées ; son résultat remonte dans GitLab | J3 |
| Artifactory | Reçoit les paquets de Jenkins ; lecture seule après la dernière migration | J3 |
| Ansible (INT-ANS) | Devient le runner protégé : aucun serveur de plus | Gardé |
| API gateway | Gardée, puis doublée ; produit à confirmer | Gardée |

**Ordre de migration.** L'interface de GlossaLearn d'abord (pilote), puis
les autres interfaces et services, et en dernier les services reliés aux
bases de données les plus critiques. Pour chaque application, l'ancienne
chaîne n'est retirée qu'après une release et un retour arrière réussis
avec la nouvelle.

## 4. Plan de mise en œuvre

<!-- Consigne du modèle : séquencement des actions avec un calendrier
prévisionnel ; responsabilités par étape (qui fait quoi) ; ressources
nécessaires (humaines, techniques, budgétaires) ; indicateurs de succès
pour chaque étape clé. -->

## 5. Gestion et sécurisation des données

<!-- Consigne du modèle : gestion des secrets et des credentials (outils,
pratiques) ; contrôle des accès et principe du moindre privilège ;
sécurisation des configurations (chiffrement, rotation des secrets) ;
recommandations pour la résilience et la continuité de service. -->

## 6. Conclusion

<!-- Consigne du modèle : résumer les choix techniques et les bénéfices
attendus ; prochaines étapes et points de vigilance pour la mise en œuvre.
À rédiger en dernier. -->

## Annexes

<!-- Consigne du modèle : schémas détaillés, extraits de configuration,
exemples de pipelines, références techniques. -->
