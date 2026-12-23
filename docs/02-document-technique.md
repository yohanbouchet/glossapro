# Document technique

Transformation DevOps de GlossaPro · Option B · Décembre 2026

## 1. Introduction

**L'essentiel.** Ce document décrit comment construire la nouvelle chaîne de
livraison de GlossaPro : GitLab CI pour automatiser, Ansible pour configurer
les serveurs, des backups testés et un monitoring centralisé. La mise en œuvre
avance par cinq jalons, sur 12 mois environ.

**Contexte technique.** GlossaPro exploite deux applications, GlossaLearn et
GlossaFlow, sur 4 serveurs physiques. La livraison passe par GitLab, Jenkins,
Artifactory et Ansible, avec des étapes manuelles entre les équipes. Le
[rapport d'analyse](01-rapport-analyse.md) a établi les constats, les besoins
et le choix des outils ; ce document en est la déclinaison technique.

**Objectifs.**

1. Décrire l'architecture visée et les règles communes (section 2).
2. Modéliser le pipeline, du commit à la production (section 3).
3. Planifier le travail : calendrier, responsables, ressources et indicateurs
   (section 4).
4. Protéger les secrets, les accès et les données, et prévoir les pannes
   (section 5).

**Périmètre.** La chaîne de livraison, la configuration des serveurs, le
monitoring, les backups et la sécurité des données. Le code des applications
et la migration vers Kubernetes ou un cloud public ne sont pas couverts.

**Public.** L'équipe plateforme, les référents Ops et les développeurs.
L'organisation des équipes et les jalons J0 à J4 sont définis dans la
[proposition de processus DevOps](03-proposition-processus-devops.md)
(section 4.4), les besoins B1 à B14 dans le rapport (section 3.1).

**Hypothèses.** Certaines informations manquent dans les documents fournis :
édition de GitLab, capacité des serveurs, produit utilisé comme API gateway,
outil de monitoring actuel. Elles sont signalées dans le texte et à confirmer
en J0.

## 2. Architecture IaC et structure de normalisation

### 2.1 Outillage retenu

Avec l'Infrastructure as Code (IaC), les serveurs sont décrits dans des
fichiers versionnés, relus et testés comme du code. Les outils ont été
comparés dans le rapport d'analyse (section 4.7).

| Outil | Rôle | À partir de | Pourquoi |
|---|---|---|---|
| Ansible | Configurer les serveurs et installer les applications | J0 pour les scripts, J2 pour tous les serveurs | Déjà en place ; sans agent à installer sur les serveurs ; idempotent |
| OpenTofu | Créer les machines et les réseaux par API | J4 | Utile seulement si l'hyperviseur ou le cloud se pilote par API |

**Idempotent** : relancer la même opération ne change rien si le serveur est
déjà dans l'état voulu
([glossaire Ansible](https://docs.ansible.com/ansible/latest/reference_appendices/glossary.html)).
Un playbook peut donc être relancé sans risque après un échec.

### 2.2 Structure des dépôts

Un dépôt par application, un pour l'infrastructure et un pour les modèles de
pipeline. Chaque équipe garde la main sur son code, et les règles communes ne
sont écrites qu'une fois.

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

Les deux environnements utilisent **les mêmes rôles** ; seules changent les
variables de `inventories/`. Une différence entre intégration et production
est donc toujours visible dans un fichier.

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

**Modularité.** Chaque application a son dépôt, son pipeline et sa version :
on peut en livrer une sans toucher aux autres. Un rôle Ansible ne fait qu'une
chose et se règle par des variables. Ajouter un service revient à créer son
dépôt, appeler les modèles de pipeline et ajouter sa machine à l'inventaire.

**Contrôles du dépôt `infrastructure`.** À chaque merge request : gitleaks
(secrets), ansible-lint (bonnes pratiques), puis une exécution à blanc sur
l'intégration (`--check --diff`), qui montre les changements sans les
appliquer. Trivy s'y ajoute en J4 pour les fichiers d'OpenTofu.

**Test des rôles partagés.** À partir de J2, chaque rôle est aussi essayé seul
avec [Molecule](https://github.com/ansible/molecule) (MIT) : il crée une
machine jetable, applique le rôle deux fois pour vérifier qu'il est
idempotent, puis supprime la machine. C'est utile ici, car une dizaine de
rôles servent à plusieurs applications.

### 2.4 Architecture cible

L'état visé est celui de la fin de J3. Le schéma reprend la représentation de
la cartographie actuelle (rapport, section 2.5).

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
  subgraph TOOLS["Outils"]
    GIT["INT-GIT · GitLab<br/>code, CI, registries"]
    RUN["INT-RUN · runner<br/>build et tests"]
    SON["INT-SON · SonarQube"]
    ANS["INT-ANS · Ansible<br/>runner protégé<br/>déploiement et release"]
    MON["INT-MON · métriques et logs<br/>Prometheus<br/>Grafana · Loki"]
    BAK["INT-BAK · dépôt de backups"]
  end
  OFF[("Copie chiffrée hors ligne<br/>autre site")]
  USERS --> PROD
  LB --> GSL
  LB --> GSF
  GSFF --> GSFB1 --> GSFB2
  GSFB1 --> GSFDB
  GSFB2 --> GSFDB
  GSLF --> GSLB1 --> GSLB2
  GSLB1 --> GSLDB
  GSLB2 --> GSLDB
  GSLB2 --> GSLR
  GIT -- "jobs" --> RUN
  RUN --> SON
  GIT -- "paquets" --> ANS
  ANS --> STG
  ANS --> PROD
  PROD --> MON
  GSFDB --> BAK
  GSLDB --> BAK
  BAK --> OFF
  classDef default fill:#ffffff,stroke:#374151,color:#1f2937
  classDef nouveau fill:#dcfce7,stroke:#166534,stroke-width:2px,color:#1f2937
  class STGA,RUN,SON,MON,BAK,OFF nouveau
  style PROD fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style GSF fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style GSL fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style STG fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style TOOLS fill:#f9fafb,stroke:#6b7280,color:#1f2937
```

**Légende.** Fond vert, cadre vert épais : élément nouveau, ou absent de
l'inventaire actuel. Fond blanc : élément existant ; « 001 et 002 » signale un
deuxième exemplaire à créer. Jenkins et Artifactory n'apparaissent plus : ils
sont arrêtés en J3.

**Description du schéma.** Les utilisateurs passent par une API gateway
doublée. Chaque application garde ses services actuels, en deux exemplaires.
GitLab porte le code, les pipelines et les paquets. Un premier runner
construit et teste ; un second, protégé, est le seul à pouvoir modifier les
serveurs avec Ansible : déploiement automatique en intégration, release en
production déclenchée par une personne. Les métriques et les logs vont vers le
monitoring, les backups vers un serveur dédié, puis vers une copie hors ligne.

**Points de défaillance traités.**

| Point faible actuel | Réponse | Jalon |
|---|---|---|
| API gateway en un seul exemplaire | Deux exemplaires et une adresse IP virtuelle (Keepalived). Si la gateway actuelle ne sait pas répartir la charge, HAProxy est proposé devant les services | J3 |
| Services en un seul exemplaire | Deux exemplaires, sur deux serveurs physiques différents ; chacun doit tenir la charge seul, ce qu'un load test vérifie | J3 |
| Bases de données en un seul exemplaire | PostgreSQL répliqué ; MongoDB en replica set de trois membres | J3 |
| Cache de GlossaLearn en un seul exemplaire | Accepté : sa panne interrompt les notifications, pas l'application (effet exact à confirmer) | — |
| Aucun backup décrit | pgBackRest et mongodump, règle 3-2-1, sur un autre serveur physique que les bases | J1 |
| Panne découverte trop tard | Alertes sur les services, les backups et les disques | J1 |
| GitLab, dont dépend toute livraison | Backup de GitLab, y compris ses fichiers `gitlab-secrets.json` et `gitlab.rb`, et test de restore | J1 |

**À vérifier dès J0.** La capacité des 4 serveurs physiques n'est pas
documentée. Les nouveaux outils, puis le doublement des services, ne sont
possibles que si elle suffit. L'arrêt de Jenkins et d'Artifactory libère
8 vCPU, 32 Go de mémoire et 300 Go de disque (cartographie, p. 4), mais
seulement en J3.

### 2.5 Flux réseau et protocoles

Tout flux absent de ce tableau est bloqué par défaut.

| De | Vers | Protocole | Usage |
|---|---|---|---|
| Utilisateurs | API gateway | HTTPS | Seule entrée depuis Internet |
| Interfaces, services | Services | API REST en HTTPS | Échanges applicatifs |
| Services | Bases de données | Protocole de la base, chiffré par TLS | Lecture et écriture |
| Runners | GitLab | HTTPS | Le runner va chercher ses jobs : aucun port à ouvrir vers lui |
| Runner protégé | Serveurs | SSH par clé | Ansible, depuis cette seule machine |
| Serveurs (Grafana Alloy) | Prometheus et Loki | HTTPS | Envoi des métriques système et des logs, par un seul agent |
| Prometheus | Services | HTTPS | Collecte des métriques des applications |
| Serveur de backup | Bases de données | SSH ou TLS | Il lance lui-même les backups, comme le demande l'ANSSI (fiche « IT backup », R8) |
| PostgreSQL | Serveur de backup | TLS | Seule exception : le journal des modifications est envoyé en continu |
| Administrateurs | Serveurs | SSH, compte nominatif | Intervention exceptionnelle, depuis un réseau d'administration séparé |

**Monitoring.** Grafana Alloy (Apache-2.0) est le seul agent installé sur les
serveurs. Il remplace node_exporter pour les métriques, et Promtail pour les
logs, qui n'est plus maintenu depuis le 02/03/2026
([Grafana](https://grafana.com/docs/loki/latest/send-data/promtail/)).

## 3. Modélisation du pipeline CI/CD

### 3.1 Principes

- **Un seul build.** Le paquet testé en intégration est exactement celui
  installé en production ; seule la configuration change
  ([DORA, deployment automation](https://dora.dev/capabilities/deployment-automation/)).
- **Contrôler tôt.** Les contrôles rapides passent avant la fusion, les plus
  longs juste après, et toujours avant un déploiement.
- **Le même chemin pour tous.** Changement courant ou hotfix : mêmes étapes,
  mêmes contrôles.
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
  Note over Dev,Git: Revue, pipeline vert,<br/>puis fusion
  Git->>Run: pipeline de la main branch
  Run->>Son: analyse du code
  Son-->>Run: quality gate
  Run->>Git: paquet versionné et SBOM
  Git->>Ans: déploiement en intégration
  Ans->>Stg: installe le paquet
  Run->>Stg: integration tests et accessibilité
  Note over Dev,Git: Un membre autorisé<br/>lance la release
  Git->>Ans: release en production
  Ans->>Prd: installe le même paquet
  Ans->>Prd: smoke tests
  alt smoke tests en échec
    Ans->>Prd: réinstalle la version précédente
  end
  Ans-->>Git: résultat et notification
```

**Description du schéma.**

1. Le développeur envoie son changement dans GitLab et ouvre une merge
   request. Le runner de build lance les tests et les contrôles de sécurité.
2. Après la revue d'un pair et un pipeline vert, le changement est fusionné.
   SonarQube analyse le code et rend son verdict (quality gate) ; le paquet
   versionné et la liste de ses composants (SBOM) sont rangés dans GitLab.
3. Le runner protégé installe le paquet en intégration avec Ansible, puis les
   integration tests et le contrôle d'accessibilité sont lancés.
4. Une personne autorisée déclenche la release. Le même paquet est installé en
   production, puis vérifié par des smoke tests. S'ils échouent, la version
   précédente est réinstallée.

Pour la lisibilité, GitLab est montré comme l'émetteur des jobs ; en pratique,
ce sont les runners qui viennent les chercher.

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
| Déploiement en intégration | Ansible | Oui |
| Integration tests | Tests d'API | Oui |
| Parcours d'un utilisateur dans un navigateur | Playwright (licence Apache-2.0) | Oui |
| Accessibilité | axe-core | Oui, pour les nouvelles erreurs |
| Release en production | Ansible, après un déclenchement manuel | Oui |
| Smoke tests, rollback si échec | Ansible | Oui |

**Pipeline planifié**, chaque nuit ou chaque semaine : nouvelles failles dans
les versions déjà livrées (Trivy), secrets dans tout l'historique (gitleaks),
propositions de mise à jour (Renovate) et test de restore.

**Deux limites des éditions gratuites :**

- SonarQube Community Build n'analyse que la main branch
  ([SonarQube](https://docs.sonarsource.com/sonarqube-community-build/analyzing-source-code/ci-integration/overview)) :
  son quality gate bloque après la fusion, mais toujours avant le premier
  déploiement.
- L'analyse statique gratuite de GitLab produit un rapport à télécharger, non
  affiché dans la merge request
  ([GitLab, SAST](https://docs.gitlab.com/user/application_security/sast/)) :
  elle informe, elle ne bloque pas.

**Ce pipeline existe déjà en version réduite.** Le démonstrateur livré avec ce
document l'applique à un petit service Python, à sa page web et à sa base
PostgreSQL, sur GitHub Actions. L'annexe C donne les résultats, des extraits
et un exemple pour GitLab.

### 3.4 Ce qui change pour les étapes actuelles

| Étape actuelle | Demain |
|---|---|
| S01, ticket Jira | Inchangé ; le ticket est relié à la merge request |
| S02, code | Inchangé, avec une revue par un pair |
| S03, préparation manuelle de la release (1 h) | Version et changelog créés par le pipeline |
| S04 à S06, build, unit tests, publication (Jenkins, Artifactory) | GitLab CI et registry de GitLab |
| S07, message à l'Integration Team | Supprimé : le pipeline enchaîne |
| S08, déploiement manuel en intégration (1 h) | Ansible, automatique |
| S09, integration tests manuels (2 h) | Tests automatisés ; les tests manuels restants diminuent au fil de J2 |
| S10, message à la Production Team, puis cinq approbations | Supprimé : revue selon le risque et pipeline vert |
| S11, release manuelle (1 h) | Ansible, déclenché par une personne |

### 3.5 Dépendances et environnements

**Dépendances.**

- Les versions sont figées par un fichier de verrouillage, versionné avec le
  code : le même commit donne toujours le même build.
- Chaque version livrée a son SBOM (Software Bill of Materials), au format
  CycloneDX. Quand une faille est publiée, on sait aussitôt quelles versions
  sont touchées.
- Renovate (AGPL-3.0, auto-hébergé) ouvre une merge request pour chaque mise à
  jour. Elle passe les mêmes contrôles qu'un changement humain.

**Environnements.**

| | Intégration | Production |
|---|---|---|
| Déploiement | Automatique après la fusion | Déclenché par une personne |
| Qui peut le lancer | Le pipeline | Les personnes autorisées à fusionner dans la main branch |
| Données | Fictives ou anonymisées, jamais une copie brute de la production | Réelles |
| Configuration | `inventories/integration` | `inventories/production` |
| Horaires | Arrêtée hors des heures de travail | En continu |

Les environnements protégés de GitLab demandent l'édition Premium. Dans
l'édition gratuite, trois réglages les remplacent : la main branch protégée,
car lancer un job manuel demande le droit d'y fusionner
([manual jobs](https://docs.gitlab.com/ci/jobs/job_control/)) ; un runner
réservé aux branches protégées ; une seule mise à jour à la fois par
environnement ([resource group](https://docs.gitlab.com/ci/resource_groups/)).

**Bases de données.** Un rollback réinstalle l'ancienne application, mais ne
remet pas la base dans son état d'avant. Une migration reste donc compatible
avec la version précédente : on ajoute d'abord, on bascule ensuite, on
supprime dans une version ultérieure
([Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)). Un
backup est vérifié avant chaque migration.

### 3.6 Intégration avec l'existant

| Solution existante | Intégration | Fin |
|---|---|---|
| Jira | [Intégration GitLab](https://docs.gitlab.com/integration/jira/), disponible dans l'édition gratuite : le numéro du ticket relie la merge request | Gardé |
| Jenkins | Continue pour les applications non migrées ; son résultat remonte dans GitLab | J3 |
| Artifactory | Reçoit les paquets de Jenkins ; lecture seule après la dernière migration | J3 |
| Ansible (INT-ANS) | Devient le runner protégé : aucun serveur de plus | Gardé |
| API gateway | Gardée, puis doublée ; produit à confirmer | Gardée |

**Ordre de migration.**

1. **Le pilote : l'interface de GlossaLearn.** Pas de base de données, et un
   expert dans l'équipe.
2. **GlossaFlow** : l'interface, puis les deux services. C'est là que les
   délais de déploiement pèsent le plus ; son équipe, sans expert, profite de
   l'expérience du pilote.
3. **Les deux services de GlossaLearn**, reliés à MongoDB.

Pour chaque application, l'ancienne chaîne n'est retirée qu'après une release
et un rollback réussis avec la nouvelle.

## 4. Plan de mise en œuvre

Ce plan applique la feuille de route de la proposition (section 4.4).

**Que valent ces chiffres ?** Les valeurs de départ viennent des documents de
GlossaPro. Les durées et les charges sont des **estimations**, que rien ne
permet de vérifier aujourd'hui : elles sont corrigées avec les équipes à la
fin de chaque jalon. L'annexe B donne la référence de chaque autre valeur
retenue, ou signale qu'il n'y en a pas.

### 4.1 Calendrier prévisionnel

Le mois 1 commence quand la direction valide la proposition.

```mermaid
gantt
  %% Dates fictives : seul le numéro du mois est affiché sur l'axe
  title Calendrier prévisionnel, en mois (M1 à M12)
  dateFormat YYYY-MM-DD
  axisFormat M%-m
  tickInterval 1month
  section J0
    Failles urgentes, quick wins       :2001-01-01, 2001-02-01
  section J1
    Backups et tests de restore        :2001-02-01, 2001-04-01
    Monitoring et alertes              :2001-02-01, 2001-04-01
    Premiers tests automatisés         :2001-02-01, 2001-04-01
  section J2
    Ansible, intégration, modèles      :2001-04-01, 2001-06-01
    Migration du pilote                :2001-05-01, 2001-06-15
    GlossaFlow, trois applications     :2001-06-15, 2001-07-12
    GlossaLearn, deux services         :2001-07-12, 2001-08-01
    Tests automatisés                  :2001-04-01, 2001-08-01
  section J3
    Arrêt de Jenkins et d'Artifactory  :2001-08-01, 2001-09-01
    Composants doublés                 :2001-08-01, 2001-11-01
    Accessibilité                      :2001-09-01, 2001-11-01
  section J4
    OpenBao                            :2001-11-01, 2001-12-15
    OpenTofu                           :2001-11-15, 2001-12-31
  section Tous
    Formation                          :2001-01-01, 2001-12-31
```

**Description du schéma.** Les cinq jalons se suivent sur 12 mois. Les backups
et le monitoring (mois 2 et 3) sont prêts avant la migration des applications
(mois 5 à 7). Les premiers tests automatisés commencent au mois 2, dans la
chaîne actuelle. Jenkins et Artifactory s'arrêtent au mois 8, quand tout a
migré. La formation couvre toute la période.

| Jalon | Mois | Ce qui doit être prêt avant de commencer |
|---|---|---|
| J0 · Quick wins et urgences | 1 | Accord de la direction ; équipes informées |
| J1 · Protéger | 2 et 3 | RTO et RPO fixés ; capacité des serveurs connue ; matériel de backup disponible |
| J2 · Accélérer | 4 à 7 | Restore réussi : on ne touche pas aux déploiements sans backup testé |
| J3 · Regrouper et fiabiliser | 8 à 10 | Toutes les applications migrées dans GitLab CI ; capacité suffisante pour doubler les services |
| J4 · Transformer | 11 et 12 | Serveurs décrits dans Ansible ; hyperviseur ou cloud pilotable par API, sinon OpenTofu est reporté |

Un jalon se termine quand ses critères de sortie sont atteints, pas quand la
date est passée. En cas de retard, la suite est décalée.

**Adapter le calendrier à la vie des équipes.** Au début de chaque jalon, Diego et
les équipes remplacent les numéros de mois par des dates réelles. Ces règles sont
des choix de prudence, pas des normes :

- **Disponibilités.** Chaque équipe donne ses dates d'absence, jamais le motif.
  L'ordre des départs en congés reste fixé par l'entreprise, selon le Code du
  travail ([L3141-16](https://code.travail.gouv.fr/code-du-travail/l3141-16)).
- **Étapes risquées** (migration d'une application, arrêt d'un outil, bascule d'une
  base). Deux personnes formées sont présentes la semaine de l'opération et la
  suivante.
- **Périodes à éviter.** Vacances scolaires et fin d'année, car moins de personnes
  peuvent réagir. Pour GlossaLearn, préparation des examens et campagnes, car
  l'affluence est forte (rapport annuel, p. 3 et 4).
- **Démarrage et reprise.** Le projet commence au retour d'une période de congés,
  pas juste avant. Après chaque période de congés, un point d'équipe court rappelle
  l'objectif et les procédures.

Exemple : si le mois 1 est janvier, le mois 8 tombe en août. L'arrêt de Jenkins et
d'Artifactory passe alors en septembre, sans déplacer la fin de J3. Les deux
services de GlossaLearn ne migrent en juillet que si deux personnes formées sont
présentes. Le pilote, migré en mai et juin, pendant la préparation des examens,
se teste en intégration : sa première release avec GitLab CI attend la fin des
épreuves écrites. En 2027, OpenTofu passe en production avant le vendredi
17 décembre, veille des vacances de Noël ; les deux dernières semaines servent à
la documentation et au bilan, sans changement en production. Le calendrier de
2027, mois par mois, est dans la proposition (annexe G.8).

### 4.2 Responsabilités

La matrice RACI indique, pour chaque étape, qui **réalise** (R), qui **rend
compte** du résultat (A, *accountable*), qui est **consulté** (C) et qui est
**informé** (I). Il y a un seul A par ligne.

| Jalon | Étape | Maryam Karim | Diego | Expert DevOps | Équipe plateforme | Référents Ops | Équipes produit |
|---|---|---|---|---|---|---|---|
| J0 | Corriger les 5 failles urgentes | I | A | C | C | C | R |
| J0 | Remplacer les cinq approbations | A | R | R | C | C | C |
| J0 | Sortir les secrets des scripts et les changer | I | I | A | R | R | C |
| J1 | Fixer le RTO et le RPO | A | R | C | C | C | C |
| J1 | Backups et tests de restore | I | I | C | A, R | R | I |
| J1 | Monitoring et alertes | I | I | C | A, R | R | C |
| J2 | Ansible et modèles de pipeline | — | I | R | A, R | R | C |
| J2 | Migrer une application et ses tests | — | I | C | C | R | A, R |
| J3 | Arrêter Jenkins et Artifactory | I | A | C | R | C | C |
| J3 | Doubler les composants critiques | I | C | C | A, R | R | C |
| J3 | Accessibilité | I | I | C | C | — | A, R |
| J4 | OpenBao et OpenTofu | I | C | C | A, R | R | C |
| Tous | Suivre la feuille de route et les indicateurs | I | C | A, R | C | C | C |
| Tous | Formation et accompagnement au changement | I | C | A, R | R | R | C |
| Tous | Valider le passage au jalon suivant | I | A | R | C | C | C |
| Tous | Budget et achats | A | R | C | C | — | — |

L'Expert DevOps, rattaché à Diego, pilote la transformation ; un suppléant
volontaire de l'équipe plateforme peut prendre le relais. Les équipes
restent responsables de ce qu'elles garderont ensuite : le pipeline et les
serveurs pour l'équipe plateforme, les applications pour les équipes produit.
Chaque tâche critique a au moins deux personnes capables de la faire seules
(niveau 2 sur une échelle de 0 à 3), et trois à la fin de J4 pour les tâches
dont dépend la production. Les rôles sont proposés aux équipes, puis confirmés
par Diego ; la liste des suppléants est dans la proposition (section 3.1).

### 4.3 Ressources

**Ressources humaines.** Une journée (j) est le travail d'une personne pendant
un jour. Le pourcentage compare la charge au temps disponible.

| Jalon | Équipe plateforme | Référents Ops | Équipes produit | Total |
|---|---|---|---|---|
| J0 | 22 j (77 %) | 10 j (66 %) | 21 j (79 %) | 53 j |
| J1 | 45 j (79 %) | 22 j (72 %) | 40 j (75 %) | 107 j |
| J2 | 88 j (77 %) | 25 j (41 %) | 78 j (73 %) | 191 j |
| J3 | 55 j (64 %) | 17 j (37 %) | 57 j (71 %) | 129 j |
| J4 | 45 j (79 %) | 14 j (46 %) | 7 j (13 %) | 66 j |
| **Total** | **255 j** | **88 j** | **203 j** | **546 j** |

- **Calcul du temps disponible.** 50 % du temps des 3 personnes de l'équipe
  plateforme, 40 % pour les 2 référents Ops et 10 % pour les 14 membres des
  équipes produit, sur 19 jours par mois et par personne, congés et jours fériés
  déjà retirés (annexe B) : 70 j par mois, soit 844 j en 12 mois. Ces parts sont
  des hypothèses, à valider avec Diego.
- **Un jour sur cinq libre.** Dans chaque jalon, la charge de chaque équipe ne
  dépasse pas 80 % de son temps disponible ; sur l'année, elle en représente
  65 %. Cette marge fait partie du temps réservé au projet, comme la réserve pour
  aléas (*contingency reserve*) du PMBOK fait partie de son budget (annexe B).
  Elle couvre les absences courtes et les incidents ; une longue absence est
  couverte par le suppléant, une forte erreur d'estimation par le report de J4.
  L'Expert DevOps l'utilise à l'intérieur d'un jalon ; décaler un jalon reste la
  décision de Diego. Un jour non utilisé revient au travail habituel de l'équipe.
- **Des taux plus bas, voulus.** Les référents Ops sont occupés à 41 %, 37 % et
  46 % de leur temps disponible de J2 à J4, et les équipes produit à 13 % en
  J4 : ces jalons portent surtout sur des outils de l'équipe plateforme
  (annexe A). Si elle prend du retard, une partie de son travail peut passer
  aux référents Ops, formés à Ansible en J2.
- **Exemple d'absence.** Une personne de l'équipe plateforme absente trois semaines
  retire 7,5 j au projet. La marge de cette équipe l'absorbe en J1 (12 j) et en
  J2 (26 j) ; en J0 (6,5 j), une action est décalée. Son suppléant prend la main.
- **Fourchette.** Au début d'un projet, une estimation n'est qu'un ordre de
  grandeur, précis entre − 25 % et + 75 % (PMBOK Guide) : de 410 à 955 j
  environ. Au pire, l'équipe plateforme aurait besoin de près de 16 mois : J4
  serait reporté, et J0 à J3 tiendraient en 13 mois environ.
- **Points de tension.** Pour tenir la règle, 33 j changent de jalon sans
  changer le total : une partie de la formation des équipes produit passe de J0
  à J1, les premiers tests automatisés de J2 à J1, et la SBOM et Renovate de J2
  à J3. La limite de requêtes passe aussi en J3 : son seuil se règle d'après le
  trafic mesuré en J1, puis se vérifie par les load tests, pour ne pas bloquer
  de vrais utilisateurs pendant un pic. Les plus chargées restent l'équipe
  plateforme en J1 et en J4, et les équipes produit en J0 (79 %) : c'est là
  qu'une absence se verra le plus. En cas de retard, on décale une action ; on
  ne réduit pas les tests.
- **Premier signal de retard.** Chaque mois, les jours réels sont comparés aux jours
  prévus, équipe par équipe. L'écart se voit avant la fin du jalon.
- **Contrôle du périmètre.** Les besoins *Must have* (B1 à B5) prennent 276 j,
  soit 51 % de l'effort : moins que le seuil d'environ 60 % conseillé par le
  DSDM (rapport, section 3.1).

La formation des équipes en atelier est comprise (93 j). Ne le sont pas : le
pilotage par l'Expert DevOps, qui prépare aussi les ateliers, les 2 jours par mois
environ de Diego (hypothèse) et les formations externes. Les entretiens
individuels de 30 min prennent moins de 2 j par jalon pour les 19 personnes : ils
sont pris sur la marge. Le détail par action est en annexe A.

**Ressources techniques.**

| Ressource | Rôle | Jalon |
|---|---|---|
| `INT-RUN` | Runner de build et de tests | J0 |
| `INT-BAK`, sur un autre serveur physique que les bases | Dépôt de backups | J1 |
| Deux supports amovibles chiffrés, utilisés à tour de rôle | Copie hors ligne : l'un est toujours sur l'autre site | J1 |
| `INT-MON` | Prometheus, Grafana, Loki | J1 |
| `INT-SON` | SonarQube | J2 |
| `STG-*` | Environnement d'intégration | J2 |
| `WFR-002` et les seconds exemplaires | Redondance | J3 |
| `INT-BAO` | OpenBao | J4 |

**Budget.** Les outils retenus sont gratuits dans l'édition choisie. Les achats
ci-dessous sont à faire chiffrer ; aucun montant n'est avancé ici. Hypothèse de
départ : aucun budget supplémentaire en dehors du matériel de backup. La
dernière colonne donne la réponse prévue si la direction refuse un achat.

| À chiffrer | Jalon | Nécessité | Si la direction refuse |
|---|---|---|---|
| Stockage de backup, supports amovibles, lieu de conservation | J1 | Indispensable | La direction accepte par écrit le risque de perte des données ; backups gardés sur les serveurs existants, sans copie hors ligne |
| Serveur supplémentaire | J1 à J3 | Si la capacité actuelle ne suffit pas | Moins de composants doublés en J3, en commençant par ceux dont dépendent les clients |
| Formations externes | J0 à J4 | Option, à décider par la direction : le plan repose sur des ateliers internes | Ateliers internes, formation en situation de travail, ressources gratuites ; financement demandé à l'opérateur de compétences (proposition, annexe G.10) |
| Audit RGAA par un prestataire | J3 | Option : regard extérieur sur l'audit interne | Audit interne seul : axe-core, lecteur d'écran et grille du RGAA |
| Protection anti-DDoS de l'opérateur Internet ou de l'hébergeur | J1 | À vérifier d'abord : elle est parfois comprise dans le contrat | Limite de requêtes à l'API gateway (J3) ; filtrage demandé à l'opérateur pendant une attaque (section 5.6) |
| Compensation des astreintes | À partir de J1 | Seulement si l'on-call dépasse les heures ouvrées | On-call limité aux heures ouvrées |
| GitLab Premium | — | Option : approbations obligatoires, environnements protégés | Édition gratuite : main branch protégée et pipeline vert obligatoire (proposition, annexe D) |
| Équipement de la salle, si les serveurs sont chez GlossaPro : onduleur, détecteur d'eau, sonde de température | J1 | À vérifier d'abord : une partie existe peut-être (proposition, annexe G.9) | Risque accepté par écrit ; températures lues par le monitoring sur les serveurs, si leurs sondes le permettent |

### 4.4 Indicateurs de succès

| Jalon | Indicateur | Départ | Attendu à la fin du jalon | Mesuré par |
|---|---|---|---|---|
| J0 | Failles urgentes ouvertes | 5 | 0 | Nouvelle analyse de sécurité |
| J0 | Fréquence des déploiements | Non documentée | Valeur de départ connue, cible fixée avec la direction | Historique des releases, puis GitLab |
| J0 | Délai d'approbation | 24 h en moyenne | Objectif fixé avec la direction | GitLab |
| J1 | Restore testé | Aucun test décrit | Réussi pour PostgreSQL et MongoDB, depuis les deux copies | Compte rendu du test |
| J1 | Perte de données possible sur PostgreSQL | 3 % des transactions de 24 h perdues lors d'un incident | Environ 1 minute | Âge de la dernière archive |
| J1 | Détection d'un incident | 1 h | Quelques minutes | Alertmanager |
| J2 | Durée d'un déploiement | 8 h | 2 h | GitLab CI |
| J2 | Tests automatisés | 40 % | 80 % | Rapports de tests |
| J2 | Applications dans GitLab CI | 0 sur 6 | 6 sur 6 | GitLab |
| J3 | Disponibilité de GlossaLearn | 85 % pendant une campagne | 99,5 % sur 30 jours | Prometheus |
| J3 | Résolution d'un incident | 4 h en moyenne | 1 h | Jira et Alertmanager |
| J3 | Outils à maintenir dans la chaîne | Jenkins et Artifactory en plus de GitLab | Les deux arrêtés | Inventaire |
| J4 | Secrets de production dans OpenBao | 0 % | 100 % | Inventaire des secrets |

La fréquence des déploiements n'est donnée dans aucun document, alors que
GlossaPro déploie déjà. Elle se relève en J0 dans l'historique des releases ;
la cible est fixée ensuite.

Le temps de traitement de GlossaFlow (15 min pour 5 visées) n'est pas promis
ici, car la cause de la lenteur n'est pas connue. Les métriques de J1
serviront à la trouver.

## 5. Gestion et sécurisation des données

Trois références guident cette section : le RGPD, l'ANSSI (guide d'hygiène
informatique, fiches « DevSecOps » et « IT backup ») et le NIST Cybersecurity
Framework 2.0, utilisé comme liste de contrôle (annexe D.3).

### 5.1 Données à protéger

| Donnée | Où | Risque principal | Protection |
|---|---|---|---|
| Comptes, abonnements et résultats des utilisateurs, dont peut-être des mineurs | MongoDB (GlossaLearn) | Fuite de données personnelles | Accès limités, chiffrement, registre des traitements |
| Textes confiés par les clients | PostgreSQL (GlossaFlow) | Fuite de documents confidentiels | Les mêmes, et aucune copie en intégration |
| Secrets : mots de passe, clés, tokens | GitLab, puis OpenBao | Prise de contrôle du SI | Section 5.2 |
| Code et pipelines | GitLab | Code malveillant livré en production | Main branch protégée, revue, 2FA |
| Backups | `INT-BAK` et copie hors ligne | Vol, ou destruction par un ransomware | Chiffrement, accès séparés, copie débranchée |
| Logs | `INT-MON` | Effacement des traces, données personnelles oubliées | Envoi immédiat hors du serveur, durée limitée |

Trois points ne sont documentés nulle part et restent à établir avec la
direction : le délégué à la protection des données (DPO), le registre des
traitements et la durée de conservation des données des clients.

### 5.2 Secrets et credentials

**Principe : personne ne se transmet un mot de passe.** Une application ou un
pipeline reçoit seulement les secrets dont il a besoin, au moment où il en a
besoin. Une personne qui intervient utilise son propre compte.

| | De J0 à J3 | À partir de J4 |
|---|---|---|
| Outil | Variables CI/CD de GitLab : protégées, masquées et cachées (*masked and hidden*) ; identifiants chiffrés de Jenkins tant qu'il reste en place | OpenBao (MPL-2.0) |
| Portée | Un jeu de variables par environnement | Une policy par application et par environnement ; tout est refusé par défaut |
| Trace des accès | Limitée aux jobs | Chaque lecture est enregistrée |
| Limite | Une personne qui peut modifier le pipeline peut détourner un secret : toute modification du pipeline est relue par un référent Ops | Un outil de plus à maintenir et à sauvegarder |

Le trajet d'un secret à partir de J4 :

```mermaid
sequenceDiagram
  autonumber
  participant Git as GitLab
  participant Ans as Runner protégé (Ansible)
  participant Bao as OpenBao
  participant App as Serveur de l'application
  participant Log as Loki
  Git->>Ans: job de release et token d'identité
  Ans->>Bao: présente le token d'identité
  Note over Bao: Vérifie le projet,<br/>la branch et la policy
  Bao-->>Ans: secrets de cette application, accès de courte durée
  Bao->>Log: accès enregistré, sans la valeur du secret
  Ans->>App: fichier de configuration lisible par l'application seule
  Note over App: Lit ses secrets<br/>au démarrage
```

**Description du schéma.** GitLab donne au job de release un token d'identité
signé. Le runner protégé le présente à OpenBao, qui vérifie le projet, la
branch et les droits, puis remet les secrets de cette seule application, avec
un accès de courte durée. L'accès est enregistré sans la valeur du secret.
Ansible écrit enfin un fichier de configuration que l'application est seule à
pouvoir lire.

- **Aucun mot de passe d'OpenBao dans GitLab.** Le token d'identité suffit ; il
  existe dans l'édition gratuite
  ([ID tokens](https://docs.gitlab.com/ci/secrets/id_token_authentication/)).
- **Ouverture du coffre.** Au démarrage, OpenBao est scellé
  ([seal](https://openbao.org/docs/concepts/seal/)) : 3 personnes sur 5
  doivent donner leur part de la clé. C'est le réglage par défaut.
- **Coffre en panne.** Les applications continuent de fonctionner ; seules les
  releases attendent.
- **Traces.** OpenBao enregistre toutes les requêtes
  ([audit](https://openbao.org/docs/audit/)). Les tâches Ansible qui
  manipulent un secret utilisent `no_log: true`.

**Si un secret est publié par erreur**, l'ordre compte :

1. le révoquer et en créer un nouveau ;
2. chercher dans les logs s'il a été utilisé ;
3. le retirer du code ; le supprimer de l'historique de Git ne suffit pas, car
   il a pu être copié ;
4. écrire un post-mortem, et prévenir la CNIL si des données personnelles ont
   pu être lues (section 5.6).

### 5.3 Accès et moindre privilège

Chacun reçoit les droits nécessaires à son travail, et pas davantage.

| Profil | GitLab | Serveurs de production | Secrets de production | Données de production |
|---|---|---|---|---|
| Développeur | Propose un changement | Aucun accès ; logs et dashboards dans Grafana | Aucun | Aucun |
| Maintainer d'une équipe produit | Fusionne et lance la release | Aucun accès direct | Aucun en lecture | Aucun |
| Référent Ops | Fusionne et lance la release | Compte nominatif, ouvert pour une intervention | Aucun en permanence ; accès temporaire à ceux de son produit | Lecture, pour un diagnostic |
| Équipe plateforme | Gère `platform/` et les runners | Compte nominatif, droits d'administration tracés | Gère le coffre et ses policies | Aucune lecture courante ; restore |
| Runner protégé (`INT-ANS`) | Exécute les jobs de la main branch | Seul compte automatique autorisé à les modifier | Ceux de l'application livrée, le temps du job | Aucun |
| Application | — | Son propre compte système | Les siens | Sa base seulement, sans droits d'administration |

- **Comptes nominatifs** (ANSSI, mesure 8) et 2FA obligatoire dans GitLab.
  Grafana et OpenBao utilisent la connexion de GitLab : un seul compte à
  fermer lors d'un départ.
- **Accès temporaires.** Un accès exceptionnel a une date de fin.
- **Accès de secours.** Un compte d'urgence, sous enveloppe scellée, sert si
  GitLab ou OpenBao est en panne ; son usage déclenche une alerte.
- **Revue des droits** chaque trimestre ; la CNIL en demande au moins une par
  an ([habilitations](https://www.cnil.fr/fr/securite-gerer-les-habilitations)).
- **Départ ou changement de poste** : droits retirés le jour même, et secrets
  connus de la personne changés.

### 5.4 Configurations : chiffrement et rotation

**Chiffrement.**

| Où | Moyen | À savoir |
|---|---|---|
| Sur le réseau | TLS pour tous les flux de la section 2.5, SSH par clé | Les versions TLS 1.0 et 1.1 sont refusées |
| Disques des bases | Chiffrement du disque par Linux (LUKS) | Ni PostgreSQL ni MongoDB Community ne chiffrent eux-mêmes leurs fichiers ; pour MongoDB, c'est réservé à l'édition Enterprise |
| Backups | AES-256 avec pgBackRest ; chiffrement avant copie pour MongoDB | Désactivé par défaut dans pgBackRest |
| À long terme | Inventaire des algorithmes (J4) | Prépare le passage à la cryptographie post-quantique (rapport, section 2.4) |

**Rotation des secrets.** Renouveler un secret limite la durée pendant laquelle
une fuite non détectée est utilisable. Les références sont en annexe B.

| Secret | Fréquence | Comment |
|---|---|---|
| Tous | Aussitôt après une fuite ou un départ | Révocation, puis nouveau secret |
| Mots de passe des bases | Une fois par an ; tous les 90 jours à partir de J4 | Pipeline planifié qui change le mot de passe, puis redéploie la configuration |
| Tokens GitLab | Tous les 90 jours | Date d'expiration obligatoire : [365 jours au plus par défaut](https://docs.gitlab.com/user/profile/personal_access_tokens/) |
| Clé SSH d'Ansible | Une fois par an | Nouvelle clé installée par Ansible, puis ancienne retirée |
| Certificats TLS publics | Automatique | Durée de vie maximale : 200 jours depuis le 15/03/2026, 100 jours à partir du 15/03/2027, 47 jours à partir du 15/03/2029 ([CA/Browser Forum](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)) |
| Clé de chiffrement des backups | Tous les 2 ans | Nouvelle clé pour les nouveaux backups ; l'ancienne est gardée tant qu'un backup en dépend |

La clé des backups est gardée **hors du SI**, par deux personnes : si elle
n'existait que dans OpenBao, une panne générale rendrait les backups
illisibles.

**Configurations sûres.** Les rôles Ansible ferment les ports inutiles,
changent les mots de passe par défaut et appliquent les mises à jour de
sécurité. Une modification faite à la main est détectée par une exécution à
blanc planifiée, puis corrigée.

### 5.5 Durées de conservation et espace disque

| Donnée | Durée proposée | Pourquoi |
|---|---|---|
| Logs de sécurité : connexions, droits, secrets, releases, pare-feu | 12 mois, dont les 3 derniers consultables tout de suite | L'ANSSI demande au moins un an (mesure 36) ; la CNIL conseille entre six mois et un an ([journalisation](https://www.cnil.fr/fr/securite-tracer-les-operations)). Une durée de 12 mois respecte les deux |
| Logs techniques des applications | 31 jours | Diagnostic ; couvre la période des SLO |
| Métriques | 13 mois | Comparer un mois à celui de l'année précédente ; aucune obligation légale |
| Backups en ligne | 31 jours, à valider par la direction | Revenir avant une erreur découverte tard |
| Artifacts de la CI | 7 jours | Les versions livrées sont dans le registry, pas dans les artifacts |

**Pour ne pas remplir les disques :**

- une taille maximale est fixée dans Prometheus
  (`--storage.tsdb.retention.size`) ; 13 mois de métriques demandent environ
  35 à 70 Go (hypothèse et calcul en annexe B) ;
- la suppression des logs est activée dans Loki, qui les garde par défaut
  [sans limite de durée](https://grafana.com/docs/loki/latest/operations/storage/retention/) ;
- une alerte part quand un disque est rempli à 80 %.

Les logs ne contiennent ni mot de passe, ni texte de client.

### 5.6 Résilience et continuité de service

| Incident | Réponse | Perte de données visée |
|---|---|---|
| Release défectueuse | Smoke tests, puis version précédente réinstallée par Ansible | Aucune |
| Panne d'un serveur physique | À partir de J3, le second exemplaire prend le relais ; avant, reconstruction (avec Ansible à partir de J2) et restore | Environ 1 minute pour PostgreSQL ; pour MongoDB, l'intervalle entre deux backups jusqu'à J3 |
| Attaque DDoS | Alerte sur le trafic ; à partir de J3, nombre de requêtes limité par adresse à l'API gateway, avec un seuil réglé d'après le trafic mesuré ; si la connexion est saturée, filtrage demandé à l'opérateur Internet ou à l'hébergeur ([ANSSI](https://www.cybermalveillance.gouv.fr/medias/2019/11/NP_Guide_DDoS.pdf)) | Aucune |
| Suppression par erreur | Restore sur un serveur à part, à l'instant qui précède l'erreur, puis remise des seules données supprimées : restaurer toute la base effacerait aussi le travail fait depuis. Azure Database for PostgreSQL restaure lui aussi toujours sur un nouveau serveur ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore)) | Environ 1 minute pour PostgreSQL ; pour MongoDB, l'intervalle entre deux backups jusqu'à J3 |
| Ransomware | Procédure détaillée ci-dessous | Depuis le dernier backup sain ; au pire, depuis la dernière copie hors ligne |
| Panne de GitLab | Les applications continuent ; en urgence, Ansible est lancé depuis `INT-ANS` avec une copie du dépôt et des derniers paquets | Aucune pour les clients |
| Fuite de données personnelles | Bloquer l'accès, changer les secrets, garder les logs ; notifier la CNIL dans les 72 h s'il y a un risque, et les personnes concernées si ce risque est élevé ([CNIL](https://www.cnil.fr/fr/notifier-une-violation-de-donnees-personnelles)) | — |
| Coupure de courant | Si un onduleur est en place : arrêt propre des serveurs avant la fin de son autonomie ; au retour du courant, redémarrage dans l'ordre écrit (recommandation 3) | Aucune si l'arrêt est propre ; sinon, restore |
| Salle serveur perdue ou inaccessible (incendie, inondation) | Reconstruction ailleurs, chez un hébergeur ou dans le cloud : à la main avant J2, avec Ansible ensuite ; restore depuis la copie hors ligne (proposition, annexe G.9) | Depuis la dernière copie hors ligne |

Le délai visé est d'une heure (RTO, hypothèse à valider) pour les incidents
courants. Après un ransomware ou la perte de la salle, il sera plus long : le
premier exercice donnera une valeur réaliste. Pendant une attaque DDoS, il
dépend aussi de l'opérateur.

**Recommandations.**

1. **Séparer les backups de la production** : réseau distinct, comptes
   d'administration dédiés (ANSSI, fiche « IT backup »). Une personne qui prend
   le contrôle de la production ne doit pas pouvoir effacer les backups.
2. **Garder une copie hors ligne**, renouvelée chaque semaine au moins. C'est
   la perte maximale si le serveur de backup est détruit lui aussi : la
   direction fixe la fréquence définitive.
3. **Écrire l'ordre de redémarrage** : réseau ; serveur de backup et `INT-ANS` ;
   GitLab et OpenBao ; bases de données ; services ; interfaces ; autres
   outils.
4. **S'exercer** : un restore automatique chaque semaine, un restore depuis la
   copie hors ligne chaque trimestre, une panne complète simulée chaque année.
5. **Garder les procédures accessibles** quand le SI est arrêté : une copie
   imprimée et une copie hors ligne, avec les numéros à joindre.

La procédure contre un ransomware et le contenu de la copie hors ligne sont en
annexe D.

## 6. Conclusion

**Choix techniques et bénéfices attendus.** Ces bénéfices sont des objectifs :
les indicateurs de la section 4.4 diront s'ils sont atteints.

| Choix | Bénéfice attendu |
|---|---|
| GitLab pour le code, le pipeline et les paquets | Deux outils de moins à maintenir et plus de passage de relais manuel ; déploiement en 2 h au lieu de 8 h |
| Un seul build, contrôlé à chaque étape | Les défauts et les failles sont vus avant la production |
| Ansible et un seul runner autorisé à modifier les serveurs | Des environnements identiques et un seul chemin vers la production |
| Backups en continu, règle 3-2-1, restore testé | Perte visée d'environ une minute pour PostgreSQL |
| Prometheus, Grafana et Loki | Un incident signalé en quelques minutes au lieu d'une heure |
| Secrets dans GitLab, puis dans OpenBao | Aucun mot de passe dans le code ni transmis entre collègues |

**Prochaines étapes.**

1. Confirmer les hypothèses : édition de GitLab, capacité des serveurs, API
   gateway, protection anti-DDoS de l'opérateur.
2. Corriger les 5 failles urgentes et lancer les quick wins (J0).
3. Revoir l'estimation des charges avec les équipes.
4. Préparer le matériel de backup pour J1.

**Points de vigilance.**

- **GitLab devient indispensable.** Une panne bloque les livraisons : son
  backup et son test de restore font partie de J1.
- **L'équipe plateforme est la plus sollicitée.** Mieux vaut décaler une action
  que réduire les tests.
- **La capacité des serveurs n'est pas connue.** Elle conditionne les nouveaux
  outils et le doublement des services.
- **Un rollback ne remet pas la base de données dans son état d'avant.** Chaque
  migration reste compatible avec la version précédente.
- **Les fins de support changent.** Les versions des outils sont relues chaque
  trimestre.

## Annexes

### Annexe A. Détail de l'estimation des charges

Estimations de départ, en jours de travail, à corriger avec les équipes
(hypothèses : section 4.3). Les besoins B1 à B14 sont définis dans le rapport,
section 3.1.

| Jalon | Action | Besoin | Plateforme | Référents Ops | Équipes produit | Total |
|---|---|---|---|---|---|---|
| J0 | Corriger les 5 failles urgentes | B3 | 2 | 2 | 12 | 16 |
| J0 | QW1 et QW2 : revue unique, notifications | B7 | 2 | 1 | 1 | 4 |
| J0 | QW3 : runner, gitleaks et SAST sur 6 dépôts | B3 | 4 | 0 | 1 | 5 |
| J0 | QW4 : inventaire et changement des secrets | B3 | 5 | 3 | 1 | 9 |
| J0 | QW5 et QW6 : scripts dans Git, premier restore | B4 | 4 | 2 | 0 | 6 |
| J0 | Valeurs de départ des métriques | B5 | 2 | 0 | 1 | 3 |
| J0 | Formation : Git, secrets | B11 | 3 | 2 | 5 | 10 |
| J1 | Backups PostgreSQL et MongoDB, règle 3-2-1 | B4 | 15 | 8 | 0 | 23 |
| J1 | Backup et restore de GitLab | B4 | 4 | 0 | 0 | 4 |
| J1 | Prometheus, Grafana, Loki, alertes | B5 | 14 | 5 | 2 | 21 |
| J1 | Métriques des 6 services, SLO | B5 | 2 | 2 | 8 | 12 |
| J1 | Premiers tests automatisés, dans la chaîne actuelle | B2 | 0 | 0 | 20 | 20 |
| J1 | Comptes nominatifs, 2FA, revue des droits | B3 | 3 | 1 | 1 | 5 |
| J1 | Organisation de l'on-call | B9 | 1 | 2 | 1 | 4 |
| J1 | Formation : restore, monitoring, atelier sur les tests | B11 | 6 | 4 | 8 | 18 |
| J2 | Rôles Ansible pour les serveurs | B6 | 24 | 6 | 0 | 30 |
| J2 | Environnement d'intégration | B1 | 8 | 2 | 0 | 10 |
| J2 | Modèles de pipeline, runner protégé, SonarQube | B1 | 24 | 0 | 0 | 24 |
| J2 | Migration du pilote | B1 | 5 | 2 | 5 | 12 |
| J2 | Migration de GlossaFlow, puis des services de GlossaLearn | B1 | 10 | 10 | 20 | 40 |
| J2 | Tests automatisés, jusqu'à 80 % | B2 | 6 | 0 | 30 | 36 |
| J2 | Chemin des hotfixes | B9 | 1 | 1 | 1 | 3 |
| J2 | Formation : tests, GitLab CI, Ansible | B11 | 10 | 4 | 22 | 36 |
| J3 | Registries de GitLab, arrêt de Jenkins et d'Artifactory | B10 | 8 | 0 | 2 | 10 |
| J3 | API gateway, limite de requêtes, services doublés, load tests | B8 | 23 | 9 | 6 | 38 |
| J3 | Réplication des bases, backup continu de MongoDB | B8 | 15 | 7 | 2 | 24 |
| J3 | Passage de Redis à Valkey | B3 | 2 | 1 | 1 | 4 |
| J3 | SBOM, Renovate, pipeline planifié | B3 | 6 | 0 | 0 | 6 |
| J3 | Audit RGAA, corrections, axe-core | B12 | 1 | 0 | 32 | 33 |
| J3 | Formation : accessibilité | B11 | 0 | 0 | 14 | 14 |
| J4 | OpenBao | B3 | 14 | 2 | 4 | 20 |
| J4 | OpenTofu | B6 | 16 | 4 | 0 | 20 |
| J4 | Inventaire cryptographique | B14 | 3 | 1 | 1 | 5 |
| J4 | Mesures d'écoconception | B13 | 3 | 1 | 2 | 6 |
| J4 | Formation : OpenTofu, bases du cloud | B11 | 9 | 6 | 0 | 15 |
| **Total** | | | **255** | **88** | **203** | **546** |

### Annexe B. Références des valeurs retenues

Deux référentiels servent de repère sans être obligatoires pour GlossaPro : les
CIS Controls v8.1, bonnes pratiques de sécurité classées par priorité, et PCI
DSS v4.0.1, la norme des données de carte bancaire.

| Valeur retenue | Référence | Ce que dit la référence |
|---|---|---|
| Équipe plateforme : 50 % du temps pour le projet | [Google, SRE Book](https://sre.google/sre-book/eliminating-toil/) | Au moins 50 % du temps de chaque SRE va aux projets, le reste à l'exploitation |
| Référents Ops : 40 % ; équipes produit : 10 % ; Diego : 2 jours par mois | **Aucune norme** : hypothèses à valider avec Diego | — |
| Jours travaillés : 19 par mois et par personne | Service Public, [congés payés](https://www.service-public.gouv.fr/particuliers/vosdroits/F2258) et [jours fériés](https://www.service-public.gouv.fr/particuliers/vosdroits/F2405) | Cinq semaines de congés par an. Pour 2027 : 261 jours du lundi au vendredi − 7 jours fériés − 25 jours de congés = 229 jours. Les jours de RTT ne sont pas connus |
| Contrôle sur le vrai calendrier de 2027 : 254 jours ouvrés ; 25 jours de congés, dont trois semaines l'été, une à Noël, une en hiver ou au printemps | [Jours fériés 2027](https://calendrier.api.gouv.fr/jours-feries/metropole/2027.json) ; [calendrier scolaire](https://data.education.gouv.fr/explore/dataset/fr-en-calendrier-scolaire/) ; [L3141-19](https://code.travail.gouv.fr/code-du-travail/l3141-19) | Sept jours fériés tombent en semaine. Une fraction des congés d'au moins 12 jours ouvrables de suite. La répartition des congés est une hypothèse ; le résultat est dans la proposition (annexe G.8) |
| Maladie : couverte par la marge | [Dares, 2013](https://www.fonction-publique.gouv.fr/files/files/ArchivePortailFP/www.fonction-publique.gouv.fr/files/files/publications/hors_collections/Absences-raisons-de-sante-2013.pdf) | Sur une semaine, environ 3 % des salariés absents pour raison de santé en été et 4 % en hiver, soit moins d'une personne sur 19 en moyenne. Données de 2003 à 2011 : simple ordre de grandeur |
| Un jour sur cinq libre par équipe et par jalon : 80 % de charge au plus | **Aucune norme** : choix de prudence. Repères : [Shape Up](https://basecamp.com/shapeup/2.2-chapter-08) ; [manuel fondé sur le PMBOK 6](https://pressbooks.ulib.csuohio.edu/projectmanagement2ndedition/chapter/9-4-establishing-the-project-budget/) | Shape Up laisse 2 semaines sans travail planifié après chaque cycle de 6 semaines, soit 25 % du temps. Le PMBOK compte la réserve pour aléas dans le coût prévu du projet |
| Suppléant : niveau 2 sur une échelle de 0 à 3 | [OpenClassrooms](https://openclassrooms.com/fr/courses/7906236-ameliorez-l-efficacite-de-votre-equipe/8043531-definissez-le-niveau-actuel-des-competences) | 0 : aucune connaissance ; 1 : fait avec de l'accompagnement ; 2 : autonome ; 3 : capable de former |
| Trois personnes pour les tâches dont dépend la production, à la fin de J4 | **Aucune norme** : règle de prudence | Avec deux personnes, une absence pendant les congés de l'autre laisse la tâche sans personne |
| Deux exemplaires par service | [Google, SRE Book](https://sre.google/sre-book/service-best-practices/) | Deux de plus que le nécessaire pendant un pic (N + 2). Écart assumé : un seul de plus, car GlossaPro n'a que 4 serveurs physiques |
| Fourchette de − 25 % à + 75 % | PMBOK Guide, 6e édition, cité par [Rebel's Guide to PM](https://rebelsguidetopm.com/rom-estimate/) | Précision d'un ordre de grandeur en début de projet |
| Ouverture du coffre : 3 parts sur 5 | [OpenBao](https://openbao.org/docs/commands/operator/init/) ; PCI DSS, 3.7.6 | Réglage par défaut ; une clé ne dépend jamais d'une seule personne |
| Tokens et mots de passe des bases : 90 jours | [CIS AWS Foundations Benchmark, 1.13](https://docs.aws.amazon.com/securityhub/latest/userguide/iam-controls.html) | Clés d'accès renouvelées tous les 90 jours au plus ; appliqué ici par analogie |
| Mots de passe des bases : un an jusqu'à J4 | PCI DSS, 8.6.3 | Fréquence fixée par une analyse de risque. Écart assumé : avant OpenBao, le changement est manuel |
| Clé SSH d'Ansible : un an ; clé des backups : 2 ans | [NIST SP 800-57, partie 1, tableau 1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf) | Clé privée d'authentification : 1 à 2 ans ; clé de chiffrement de données : 2 ans au plus |
| Logs de sécurité : 12 mois | ANSSI, guide d'hygiène, mesure 36 ; CNIL ; PCI DSS, 10.5.1 | Au moins un an ; six mois à un an ; 12 mois, dont 3 consultables immédiatement |
| Logs techniques : 31 jours | [Google Cloud](https://cloud.google.com/logging/quotas) ; [Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-retention-configure) | 30 jours par défaut chez les deux |
| Métriques : 13 mois | [Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) | 15 mois ; 13 suffisent pour comparer un mois à celui de l'année précédente |
| Backups en ligne : 31 jours | [Amazon RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html) ; [Azure Database for PostgreSQL](https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/concepts-backup-restore) | Jusqu'à 35 jours chez les deux |
| Revue des droits : chaque trimestre | CIS Controls, 5.1 ; CNIL | Au moins chaque trimestre ; au moins chaque année |
| Copie hors ligne : chaque semaine au moins | CIS Controls, 11.2 ; ANSSI, fiche « IT backup », R12 | Backups automatiques au moins chaque semaine ; la copie hors ligne peut être moins fréquente que les backups en ligne |
| Restore testé : chaque trimestre au moins | CIS Controls, 11.5 | Chaque trimestre, ou plus souvent |
| Exercice de panne complète : chaque année | CIS Controls, 17.7 | Exercice de réponse à incident au moins une fois par an |
| Alerte disque : 80 % | [Prometheus](https://prometheus.io/docs/prometheus/latest/storage/) | Ne pas réserver plus de 80 à 85 % du disque aux métriques |

Les CIS Controls sont publiés par le
[Center for Internet Security](https://www.cisecurity.org/controls/v8-1), PCI
DSS par le
[PCI Security Standards Council](https://www.pcisecuritystandards.org/document_library/).

**Espace disque des métriques.** Prometheus donne une formule : durée en
secondes × mesures par seconde × 1 à 2 octets
([stockage](https://prometheus.io/docs/prometheus/latest/storage/)). Avec une
hypothèse de 30 000 séries relevées toutes les 30 secondes, soit 1 000 mesures
par seconde, 13 mois occupent environ 35 à 70 Go. Le volume réel est mesuré en
J1.

**Chiffrement des bases.** Sources :
[PostgreSQL](https://www.postgresql.org/docs/current/encryption-options.html),
[MongoDB](https://www.mongodb.com/docs/manual/core/security-encryption-at-rest/),
[pgBackRest](https://pgbackrest.org/configuration.html).

Sources consultées le 15/12/2026 ; jours travaillés et maladie, le 21/12/2026 ;
calendrier de 2027 et règle des trois personnes, le 22/12/2026.

### Annexe C. Démonstrateur, extraits et exemple de pipeline

#### C.1 Ce que le démonstrateur prouve

Le code est dans ce dépôt ; le [README](../README.md) explique comment
l'utiliser. Le service imite le moteur de traduction (GSF-BACK-002), avec
sa base PostgreSQL.

| Règle de ce document | Comment elle est vérifiée | Où |
|---|---|---|
| Un seul build (3.1) | Le paquet testé en intégration est celui installé en production ; son empreinte SHA-256 est contrôlée | Jobs `build`, `integration`, `production` |
| Mêmes rôles partout (2.2) | Deux inventaires, les mêmes playbooks | `infrastructure/inventories/` |
| Idempotence (2.1) | `site.yml` est lancé deux fois : la seconde ne doit rien changer | Job `integration` |
| Les composants fonctionnent ensemble (3.3) | 6 integration tests : bonne version installée, base joignable, textes enregistrés puis relus à l'identique (accents et tentative d'injection SQL compris), texte inconnu signalé | `app/tests/integration/` |
| Parcours d'un utilisateur (3.3) | 4 tests dans Chrome : enregistrer puis chercher, texte inconnu, utilisation au clavier seul, HTML affiché sans être exécuté | `app/tests/e2e/` |
| Accessibilité (3.3) | axe-core analyse 2 pages ; une seule erreur bloque la fusion. Il ne trouve qu'une partie des défauts : l'audit RGAA reste nécessaire | `app/tests/e2e/` |
| Rollback automatique (5.6) | Une version défectueuse est installée exprès : la précédente doit revenir, avec ses données | `scripts/rollback-test.sh` |
| Backup avant chaque migration, restore testé (3.5 et 5.6) | Le dernier backup est restauré dans une base temporaire, puis relu | `restore_test.yml` |
| Une personne décide de la production (3.1) | Le job attend une approbation | Job `production` |
| Nouvelles failles dans les versions livrées (3.3) | Chaque lundi, la SBOM de la version en production est analysée | Job `production-scan` |

Trois différences avec la cible, liées au cadre de la démonstration : les
serveurs sont des machines jetables, SonarQube est recréé à chaque
exécution, et Dependabot, intégré à GitHub, remplace Renovate.

#### C.2 Extrait : installer, ou revenir à la version précédente

Extrait de `infrastructure/playbooks/deploy.yml`. Si une tâche du `block`
échoue, Ansible exécute le `rescue`.

```yaml
- name: Install, or go back to the previous version
  block:
    - name: Install the new version
      ansible.builtin.include_role:
        name: python_app
      vars:
        python_app_version: "{{ translation_version }}"
    - name: Run the smoke tests
      ansible.builtin.include_role:
        name: python_app
        tasks_from: smoke_test
      vars:
        python_app_version: "{{ translation_version }}"
  rescue:
    - name: Put the previous version back
      ansible.builtin.include_role:
        name: python_app
        tasks_from: activate
      vars:
        python_app_version: "{{ python_app_current_version }}"
      when: python_app_current_version != ""
```

Le fichier complet vérifie ensuite la version remise, puis laisse le job
en échec : l'équipe doit chercher la cause.

#### C.3 Exemple pour GitLab : du paquet à la production

Cet exemple reprend les scripts et les playbooks du démonstrateur. Il
respecte le [schéma officiel](https://docs.gitlab.com/ci/yaml/) de GitLab,
mais n'a pas encore été exécuté : ce sera fait en J2, avec le pilote. Les
contrôles de la section 3.3 viendront des modèles de `ci-components`.

```yaml
stages: [build, integration, production]

# Une exécution par merge request, puis une après la fusion.
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

variables:
  VERSION: "0.0.0" # en J2 : calculée d'après les commits

build:
  stage: build
  tags: [build] # runner INT-RUN
  script:
    - ./scripts/build-package.sh "$VERSION"
  artifacts:
    paths: [dist/]
    expire_in: 1 week

# Modèle commun : seul l'environnement change. Le mot de passe de la base
# vient d'une variable protégée et masquée, TRANSLATION_DB_PASSWORD.
.deploy:
  tags: [ansible] # runner protégé INT-ANS
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  script:
    - cd infrastructure
    - uv sync --locked
    - uv run --no-sync ansible-galaxy collection install
      --requirements-file requirements.yml
    - uv run --no-sync ansible-playbook
      --inventory "inventories/$CI_ENVIRONMENT_NAME" playbooks/deploy.yml
      --extra-vars "translation_version=$VERSION"
      --extra-vars "translation_package=$CI_PROJECT_DIR/dist/translation-service-$VERSION.tar.gz"

integration:
  extends: .deploy
  stage: integration
  environment:
    name: integration

production:
  extends: .deploy
  stage: production
  environment:
    name: production
  resource_group: production # une seule mise à jour à la fois
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual # une personne autorisée à fusionner la déclenche
```

#### C.4 Références techniques

| Sujet | Documentation officielle |
|---|---|
| Pipeline GitLab | [Syntaxe de `.gitlab-ci.yml`](https://docs.gitlab.com/ci/yaml/), [CI/CD components](https://docs.gitlab.com/ci/components/) |
| Pipeline du démonstrateur | [GitHub Actions](https://docs.github.com/en/actions) |
| Ansible | [Blocs et gestion des erreurs](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_blocks.html), [ansible-lint](https://docs.ansible.com/projects/lint/) |
| Backup et restore | [PostgreSQL, `pg_dump`](https://www.postgresql.org/docs/18/app-pgdump.html) |
| Tests de bout en bout et accessibilité | [Playwright](https://playwright.dev/python/), [axe-core](https://github.com/dequelabs/axe-core) |
| Versions et commits | [SemVer](https://semver.org/lang/fr/), [Conventional Commits](https://www.conventionalcommits.org/fr/v1.0.0/) |
| SBOM | [CycloneDX](https://cyclonedx.org/) |

### Annexe D. Situations d'urgence et contrôle de couverture

#### D.1 Ransomware : les étapes, dans l'ordre

Elles suivent les conseils de
[Cybermalveillance.gouv.fr](https://www.cybermalveillance.gouv.fr/tous-nos-contenus/fiches-reflexes/rancongiciels-ransomwares)
et de
[l'ANSSI](https://www.cybermalveillance.gouv.fr/medias/2019/11/anssi-guide-attaques_par_rancongiciels_tous_concernes-v1.0.pdf).

1. **Isoler.** Couper Internet et débrancher du réseau les serveurs
   touchés, en commençant par protéger `INT-BAK`. Ne pas éteindre les
   machines : leur mémoire contient des preuves.
2. **Organiser la réponse.** Diego réunit les personnes concernées et
   ouvre un registre des événements. La rançon n'est pas payée : rien ne
   garantit de récupérer les données.
3. **Garder les preuves et porter plainte**, avant toute réinstallation. Le
   délai est de 72 h pour être indemnisé par une assurance cyber.
4. **Notifier la CNIL dans les 72 h** s'il y a un risque pour les personnes,
   **même sans fuite constatée** : des données personnelles devenues
   inaccessibles sont déjà une violation
   ([CNIL](https://www.cnil.fr/fr/violations-de-donnees-personnelles-les-regles-suivre)).
   Informer aussi les clients de l'interruption.
5. **Trouver l'entrée de l'attaquant et la fermer**, sinon l'attaque
   recommence.
6. **Reconstruire.** Réinstaller les systèmes depuis une source sûre, puis
   appliquer Ansible avec la copie du dépôt `infrastructure`.
7. **Vérifier, puis restaurer** : depuis `INT-BAK` s'il est intact, sinon
   depuis la copie hors ligne. Choisir un backup antérieur à l'intrusion.
8. **Changer tous les secrets**, rouvrir le service, puis écrire le
   post-mortem.

#### D.2 Contenu de la copie hors ligne

Si un ransomware chiffre tous les serveurs, GitLab l'est aussi : le code, les
paquets et les rôles Ansible doivent donc être dans cette copie, pas seulement
les bases.

| Contenu | Pourquoi |
|---|---|
| Bases PostgreSQL et MongoDB | Données des clients |
| GitLab : dépôts, paquets, `gitlab-secrets.json` et `gitlab.rb` | Code, versions livrées et rôles Ansible |
| OpenBao, à partir de J4 | Secrets, illisibles sans les parts de la clé |
| Logs de sécurité | Enquête, même si `INT-MON` est détruit |
| Procédures et liste des contacts | Utilisables quand tout est arrêté |

La clé de chiffrement n'est jamais sur le même support.

#### D.3 Contrôle de couverture

Les six fonctions du [NIST CSF 2.0](https://www.nist.gov/cyberframework) ont
toutes une réponse :

| Fonction | Réponse chez GlossaPro |
|---|---|
| Govern (gouverner) | Responsabilités (section 4.2), RTO et RPO validés par la direction |
| Identify (identifier) | Données à protéger (5.1), inventaire des serveurs, SBOM |
| Protect (protéger) | Secrets, accès, chiffrement (5.2 à 5.4) |
| Detect (détecter) | Contrôles du pipeline, logs, alertes (3.3 et 5.5) |
| Respond (répondre) | Procédures par incident, post-mortem |
| Recover (rétablir) | Backups, restore, exercices |
