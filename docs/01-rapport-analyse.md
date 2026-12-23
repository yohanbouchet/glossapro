# Rapport d'analyse

Transformation DevOps de GlossaPro · Option B · Décembre 2026

## Synthèse pour la direction

**Le constat.** Les technologies de GlossaPro sont actuelles et maintenues.
Ce qui freine, c'est la façon de livrer et de surveiller.

| Sujet | Aujourd'hui | Objectif |
|---|---|---|
| Durée d'un déploiement | 8 h | 2 h |
| Attente de cinq approbations | 24 h en moyenne | Revue adaptée au risque |
| Tests automatisés | 40 % | 80 % |
| Failles critiques | 15, dont 5 urgentes | Contrôle à chaque changement |
| Résolution d'un incident | 4 h en moyenne ; deux incidents détectés après 1 h | 1 h |
| Disponibilité de GlossaLearn en campagne | 85 % | 99,5 % |
| Backups | Aucun décrit ; 3 % des transactions de 24 h perdues lors d'un incident | Backups automatiques et testés |

**Les causes.** Les équipes Dev et Ops se transmettent le travail par
messages. Deux personnes portent 43 % du temps mesuré sur la chaîne de
livraison. Le savoir repose sur quelques personnes : GlossaFlow n'a qu'une
personne confirmée par spécialité. Les outils sont mal reliés : 15 % des builds
étaient en erreur au dernier déploiement.

**Les cinq besoins indispensables.**

1. Livrer sans transmission manuelle.
2. Tester automatiquement.
3. Contrôler la sécurité à chaque changement.
4. Sauvegarder, et prouver que la restauration fonctionne.
5. Surveiller tout le SI depuis un seul endroit.

**Les choix recommandés.** GitLab, déjà en place, devient la plateforme
unique : il remplace Jenkins et Artifactory. Des outils open source comblent
les manques : SonarQube, Trivy et gitleaks pour la sécurité, pgBackRest pour
les backups, Prometheus, Grafana et Loki pour le monitoring. Ansible, déjà
en place, configure les serveurs.

**La méthode.** Avancer par étapes : d'abord protéger, puis accélérer, enfin
transformer. Deux obligations s'appliquent dès maintenant : la protection
des données personnelles (RGPD) et l'accessibilité de la vente en ligne,
obligatoire depuis le 28/06/2025.

## 1. Introduction

**Contexte.** GlossaPro édite deux logiciels : GlossaFlow, pour la
traduction automatique, et GlossaLearn, pour l'apprentissage des langues. Sa
croissance rapide a révélé des retards de livraison, des pannes et des
failles, chiffrés par le rapport annuel. La direction technique engage une
transformation DevOps et demande d'abord un état des lieux.

**Objectifs.** Évaluer l'existant, classer les besoins des équipes par
priorité et comparer les solutions possibles. Ce rapport sert de base
commune ; il ne décrit pas la mise en œuvre.

**Périmètre.** La chaîne de livraison, l'organisation des équipes, la stack
technique, la sécurité, les données, le SI, l'accessibilité et l'impact
écologique. Le code des applications n'est pas analysé.

**Parties prenantes.**

| Partie prenante | Rôle dans la transformation |
|---|---|
| Maryam Karim, CTO | Commanditaire ; valide les priorités |
| Diego Mendez, responsable infrastructure | Dirige les quatre équipes ; référent technique |
| Expert DevOps | Auteur du rapport ; pilote la transformation |
| Équipes GlossaLearn (9) et GlossaFlow (5) | Développent les applications |
| Integration Team (2) et Production Team (3) | Déploient et exploitent |
| Clients et utilisateurs, dont des élèves et des personnes en situation de handicap | Subissent les pannes, les lenteurs et les défauts d'accessibilité |

**Méthode.** L'analyse s'appuie sur les trois documents fournis : le rapport
annuel, le schéma organisationnel et la cartographie du SI. Les numéros de
page entre parenthèses renvoient au rapport annuel, sauf mention contraire.
Quand une information manque, une **hypothèse** est écrite comme telle, à
valider avec le responsable infrastructure.

**Suite.** Deux documents s'appuient sur ce rapport : le
[document technique](02-document-technique.md), pour les équipes, et la
[proposition de processus DevOps](03-proposition-processus-devops.md), pour
la direction, avec un glossaire en annexe C. Les détails et les preuves sont
dans les annexes A à F.

## 2. Analyse de l'existant

### 2.1 Processus CI/CD : la chaîne de livraison actuelle

**En bref.** De la préparation de la release à la production, il faut environ
34 h 30, et 78 % de ce temps est de l'attente.

La chaîne a été analysée par un value stream mapping (VSM) : chaque étape est
placée dans l'ordre, avec sa durée et ses attentes.

```mermaid
flowchart TB
  subgraph DEV["1 · Développement et CI"]
    direction LR
    S01["S01 · Product Owner<br/>Ticket Jira<br/>MANUEL · non chiffré"]
    S02["S02 · Développeur<br/>Code dans GitLab<br/>MANUEL · non chiffré"]
    S03["S03 · Développeur<br/>Prépare la release<br/>MANUEL · 1 h"]
    S04["S04 · Jenkins<br/>Build<br/>AUTO · 30 min"]
    S05["S05 · Jenkins<br/>Unit tests<br/>AUTO · 1 h"]
    S06["S06 · Jenkins<br/>Publie sur Artifactory<br/>AUTO · 30 min"]
    S01 --> S02 --> S03 --> S04 --> S05 --> S06
  end
  subgraph INT["2 · Tests en environnement d’intégration"]
    direction LR
    S07["S07 · Développeur<br/>Prévient l'Integration Team<br/>MANUEL · 15 min"]
    S08["S08 · Integration Team<br/>Déploiement en intégration<br/>MANUEL · 1 h"]
    S09["S09 · Integration Team<br/>Integration tests<br/>MANUEL · 2 h"]
    KO["Si KO : retour<br/>au développeur (S02)"]
    S07 --> S08 --> S09 -. KO .-> KO
  end
  subgraph PROD["3 · Passage en production"]
    direction LR
    S10["S10 · Integration Team<br/>Prévient la Production Team<br/>MANUEL · 15 min"]
    W1[/"ATTENTE<br/>Validations manuelles<br/>+3 h (jusqu'à +6 h)"/]
    W2[/"ATTENTE<br/>5 approbations<br/>+24 h (parfois > 48 h)"/]
    S11["S11 · Production Team<br/>Release en production<br/>MANUEL · 1 h"]
    S10 --> W1 --> W2 --> S11
  end
  DEV --> INT
  INT -- "OK" --> PROD
  classDef manuel fill:#fde2e1,stroke:#b42318,color:#1f2937
  classDef auto fill:#dbeafe,stroke:#1d4ed8,color:#1f2937
  classDef attente fill:#fef3c7,stroke:#b45309,color:#1f2937,stroke-dasharray:6 4
  classDef retour fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-dasharray:3 3
  class S01,S02,S03,S07,S08,S09,S10,S11 manuel
  class S04,S05,S06 auto
  class W1,W2 attente
  class KO retour
```

**Description du schéma.** La chaîne compte onze étapes, en trois phases.

1. **Développement et CI.** Un ticket Jira (S01), le code dans GitLab (S02),
   la préparation manuelle de la release (S03, 1 h), puis trois étapes
   automatiques dans Jenkins : build (S04, 30 min), unit tests (S05, 1 h) et
   publication sur Artifactory (S06, 30 min).
2. **Intégration.** Le développeur prévient l'Integration Team (S07,
   15 min), qui déploie (S08, 1 h) et teste à la main (S09, 2 h). En cas
   d'échec, le travail retourne au développeur.
3. **Production.** L'Integration Team prévient la Production Team (S10,
   15 min). La demande attend des validations (3 h) et cinq approbations
   (24 h), puis la release est faite à la main (S11, 1 h).

| Indicateur | Valeur | Calcul ou source |
|---|---|---|
| Étapes manuelles | 8 sur 11 | Cohérent avec les 70 % de tâches non automatisées (p. 6) |
| Process time, de S03 à S11 | 7 h 30, dont 2 h automatiques | Somme des durées du schéma organisationnel ; proche des 8 h par déploiement du rapport annuel (p. 3 et 6) |
| Attentes | 27 h en moyenne ; 54 h ou plus au pire | Validations et approbations (p. 9) |
| Lead time estimé | 34 h 30 en moyenne ; 61 h 30 ou plus au pire | Process time + attentes |
| Flow efficiency | 22 % en moyenne ; 12 % au pire | Process time ÷ lead time |
| Taux d'erreur | 15 % des builds ; 10 bugs critiques en production | Dernier déploiement (p. 6 et 9) |
| Fréquence des déploiements | Non documentée | À relever dans l'historique des releases, avant tout changement |

**Forces.**

- Build, unit tests et publication sont déjà automatiques.
- Chaque changement part d'un ticket et d'un code versionné dans GitLab.
- Les étapes et leurs durées sont écrites : les progrès seront mesurables.

**Points faibles.** Dix points de friction sont retenus ; les besoins de la
section 3 s'y réfèrent.

| N° | Point de friction | Type | Preuve |
|---|---|---|---|
| F1 | Préparation manuelle de la release | Tâche répétitive | S03, 1 h à chaque fois |
| F2 | Passage de relais par message entre équipes | Handoff | S07 et S10 ; 4 h de retard au dernier déploiement majeur (p. 6) |
| F3 | Déploiement et release manuels | Tâche répétitive | S08 et S11, 1 h chacun |
| F4 | Integration tests manuels, en fin de chaîne | Bottleneck | S09, 2 h ; deux personnes portent 3 h 15 sur 7 h 30 (43 %) |
| F5 | Validations et cinq approbations | Attente | Environ 27 h (p. 9) |
| F6 | Synchronisation fragile entre GitLab et Jenkins | Travail à refaire | 15 % des builds en erreur au dernier déploiement (p. 9) |
| F7 | Incidents détectés tard | Détection | Une heure pour une attaque et pour une panne (p. 4 et 8) |
| F8 | Réparation lente | Recovery | 4 h pour 1 h visée ; 3 % de transactions perdues (p. 5 et 8) |
| F9 | Chemin d'un hotfix non défini | Traçabilité | Non documenté |
| F10 | Défauts découverts en production | Travail à refaire | 10 bugs critiques ; 40 % de tests automatisés (p. 6) |

**Risques.**

- **Un hotfix mal contrôlé.** Par la chaîne normale, il attend environ
  27 h ; en dehors, il échappe aux contrôles.
- **Une erreur humaine en production**, car la release est faite à la main.
- **Des clients qui partent** : les réclamations sur GlossaFlow ont augmenté
  de 25 % en six mois (p. 3).

Les hypothèses de calcul et l'analyse de la réparation après incident sont en
annexe A.

### 2.2 Organisation des équipes

**En bref.** Les équipes sont déjà organisées par produit, mais Dev et Ops
travaillent séparément, et tout repose sur quelques personnes.

Les quatre équipes (19 personnes) dépendent de Diego Mendez, lui-même
rattaché à Maryam Karim (schéma organisationnel, p. 2-3).

| Équipe | Effectif | Composition et niveaux | Compétences DevOps |
|---|---|---|---|
| GlossaLearn (Dev) | 9 | 2 UX, 3 backend Java, 4 frontend Angular ; 1 expert, 4 confirmés, 4 débutants | « Limitées » |
| GlossaFlow (Dev) | 5 | 1 UX, 2 backend Node.js, 2 frontend React ; 3 confirmés, 2 débutants | « Faibles » |
| Integration Team (Ops) | 2 | 2 confirmés | Non précisées |
| Production Team (Ops) | 3 | 1 expert, 2 confirmés | Non précisées |

**Forces.**

- Chaque équipe Dev réunit UX, backend et frontend : c'est la base d'une
  équipe capable de livrer son produit seule.
- Dev et Ops ont le même responsable : les arbitrages sont simples.
- La direction a reconnu les problèmes et prévoit des formations (p. 6
  et 10).

**Points faibles.**

- **Des silos.** La collaboration est « insuffisante » (p. 6). Au dernier
  déploiement majeur, des erreurs de communication ont coûté 4 h de retard
  et 20 % de coûts opérationnels en plus.
- **Deux cultures techniques.** Les Devs travaillent dans Git ; les Ops
  utilisent des scripts rangés sur un serveur et des outils « pas
  compatibles avec Git » (p. 7).
- **Une approbation lourde.** Cinq personnes approuvent chaque déploiement.
  Selon [DORA](https://dora.dev/capabilities/streamlining-change-approval/),
  ce type d'approbation externe ralentit sans preuve de meilleure qualité ;
  la revue par les pairs et les contrôles automatiques sont préférables.
- **Des compétences à renforcer.** 60 % des équipes ne maîtrisent pas
  pleinement les outils cloud (p. 6).
- **Des rôles absents** : sécurité, monitoring, on-call. Le Product Owner ne
  figure pas dans l'organigramme, et les deux services Python n'ont pas de
  développeur attitré.

**Risques.**

- **Dépendance à quelques personnes** : un seul expert côté Ops, un seul côté
  Dev, et deux personnes pour toute l'intégration. GlossaFlow est l'équipe la
  plus fragile (tableau ci-dessous).
- **Panne sans responsable**, par exemple sur le moteur de traduction.
- **Erreurs** : six personnes sur dix-neuf débutent, avec des procédures
  manuelles et peu documentées.
- **Résistance au changement** (hypothèse, à vérifier en entretien) : les Ops
  peuvent craindre de perdre le contrôle de la production.

**Que reste-t-il si la personne la plus expérimentée s'absente ?**

| Compétence | Personnes | Si elle s'absente |
|---|---|---|
| Services Python | 0 | Aucun responsable, déjà aujourd'hui |
| UX de GlossaFlow | 1 confirmée | Plus personne |
| Backend de GlossaFlow | 1 confirmée, 1 débutante | Une personne débutante, seule |
| Frontend de GlossaFlow | 1 confirmée, 1 débutante | Une personne débutante, seule |
| UX de GlossaLearn | 1 confirmée, 1 débutante | Une personne débutante, seule |
| Backend de GlossaLearn | 1 experte, 1 confirmée, 1 débutante | Une seule personne confirmée |
| Frontend de GlossaLearn | 2 confirmées, 2 débutantes | Une seule personne confirmée |
| Intégration | 2 confirmées | Une seule personne pour toute l'intégration |
| Production | 1 experte, 2 confirmées | Deux personnes confirmées, sans expert |

Ces niveaux viennent du schéma organisationnel (p. 2). Ils ne disent pas qui
souhaite apprendre ou transmettre : ce point se demande à chacun (proposition,
section 3.4).

### 2.3 Stack technologique

**En bref.** Les technologies sont bonnes. Il manque la liste des versions, et
des outils pour près de la moitié des processus.

**Outils par processus**, selon les étapes du
[cycle DevOps de GitLab](https://about.gitlab.com/topics/devops/), complétées
par le backup et la gestion des incidents :

| Processus | Outil actuel | Automatisé | Constat |
|---|---|---|---|
| Plan | Jira | Non | Tickets avec critères d'acceptation et priorités |
| Create | GitLab | Non | Code versionné |
| Verify | Jenkins pour les unit tests ; aucun pour les integration tests | En partie | Integration tests manuels |
| Package | Jenkins, Artifactory | Oui | Synchronisation « souvent défaillante » avec GitLab (p. 9) |
| Secure | Aucun | Non | Tests manuels ; 15 failles critiques (p. 4) |
| Release | Aucun ; e-mails | Non | Préparation, déploiement et release manuels |
| Configure | Ansible ; outils propriétaires | En partie | Scripts des Ops hors de Git (p. 7) |
| Monitor | Non nommé | Non précisé | « Limité », sans dashboard centralisé (p. 4 et 8) |
| Govern | Aucun | Non | Cinq approbations, sans trace décrite (p. 9) |
| Backup | Aucun décrit | Non précisé | Des données ont déjà été perdues (p. 4-5) |
| Incidents | Aucun décrit | Non précisé | Résolution en 4 h (p. 8) |

**Applications.** Java et Spring Boot, Angular, MongoDB et Redis pour
GlossaLearn ; Node.js, React, TensorFlow et PostgreSQL pour GlossaFlow ; un
service Python de chaque côté. L'annexe B donne, pour chaque composant, la
version à viser, sa fin de support et sa licence.

**Forces.**

- Tous les composants sont maintenus par leurs éditeurs.
- Interface, services et données sont séparés dans chaque application.
- La plupart des licences sont open source et permissives.

**Points faibles.**

- **Aucune version n'est documentée** : impossible de vérifier les failles
  connues et les fins de support.
- **Une stack variée pour onze développeurs** : trois langages, deux
  frameworks d'interface et deux bases de données.
- **Des mises à jour manuelles**, alors que GitLab publie une version par
  mois et Angular une version majeure tous les six mois.
- **Des licences à vérifier** : MongoDB et Redis ont des conditions plus
  restrictives ; les éditions de GitLab et d'Artifactory sont inconnues.

**Risques.**

- Une version sans support garde ses failles ouvertes.
- Une mise à jour faite dans l'urgence peut casser l'application.
- La « multiplicité des outils » (p. 9) augmente les pannes : la cible doit
  réduire leur nombre.

### 2.4 Pratiques de sécurité et de gestion des données

**En bref.** La sécurité est vérifiée tard et à la main, et la protection des
données est peu décrite.

Les pratiques sont comparées au RGPD, aux guides de l'ANSSI et à l'OWASP.
L'annexe C donne le détail des références.

| Domaine | Constat | Ce que demandent les références |
|---|---|---|
| Tests de sécurité | Manuels ; 15 failles critiques, dont 5 urgentes (p. 4) | Tests réguliers (RGPD, art. 32) et automatiques dans la CI/CD (ANSSI) |
| Mises à jour | Manuelles ; versions inconnues | Inventaire et suivi des fins de support (ANSSI, mesures 34 et 35) |
| Secrets | Emplacement inconnu ; hypothèse : en clair dans les scripts des Ops | Détection, limitation et renouvellement (OWASP, CICD-SEC-6) |
| Backup | Aucun décrit | Pouvoir rétablir les données « dans des délais appropriés » (RGPD, art. 32) et tester (ANSSI, mesure 37) |
| Logs et détection | Attaque DDoS détectée après une heure | Logs gardés un an (ANSSI, mesure 36) ; CNIL prévenue en 72 h (RGPD, art. 33) |
| Données personnelles | Citées, sans précision | Protection dès la conception (RGPD, art. 25) |
| Chiffrement | Aucune information | Chiffrement adapté au risque (RGPD, art. 32), menace quantique comprise (ANSSI) |

**Forces.**

- La direction place la sécurité parmi ses priorités (p. 4 et 10).
- Les failles sont connues et comptées : on peut les traiter par priorité.
- Chaque application a sa propre base de données.

**Points faibles.**

- Les contrôles arrivent en fin de chaîne, sans suivre le rythme des
  changements.
- Secrets, droits d'accès, chiffrement et backups ne sont pas documentés.

**Risques.**

- **Fuite de données personnelles** par une faille urgente : préjudice pour
  les utilisateurs et amende pouvant atteindre 10 M€ ou 2 % du chiffre
  d'affaires mondial (RGPD, art. 83).
- **Nouvelle perte de données**, faute de restauration testée.
- **Prise de contrôle du SI** si un secret sort des scripts (hypothèse).
- **Confidentialité à long terme** des textes des clients : des données
  copiées aujourd'hui pourraient être déchiffrées plus tard par un ordinateur
  quantique (annexe C).

### 2.5 Cartographie du SI et dépendances entre composants

**En bref.** Le SI est bien découpé, mais rien n'est doublé : une seule panne
peut arrêter les deux applications.

**État actuel.** Le schéma reprend la cartographie fournie, selon l'approche
du [modèle C4](https://c4model.com/).

```mermaid
flowchart TB
  %% GlossaLearn est déclaré avant GlossaFlow pour que GlossaFlow
  %% s'affiche à gauche.
  USERS(["Utilisateurs"])
  subgraph PROD["Production · 10 VM"]
    direction TB
    WFR["WFR-001 · couche web<br/>API gateway<br/>single point of failure"]
    subgraph GSL["GlossaLearn · apprentissage"]
      direction TB
      GSLF["GSL-FRONT-001<br/>interface · Angular"]
      GSLB1["GSL-BACK-001<br/>service principal<br/>Java · Spring Boot"]
      GSLB2["GSL-BACK-002<br/>service des exercices<br/>Python · Flask"]
      GSLDB[("GSL-DB-001<br/>MongoDB")]
      GSLR[("GSL-RED-001<br/>cache Redis")]
    end
    subgraph GSF["GlossaFlow · traduction"]
      direction TB
      GSFF["GSF-FRONT-001<br/>interface · React"]
      GSFB1["GSF-BACK-001<br/>service principal · Node.js"]
      GSFB2["GSF-BACK-002<br/>moteur de traduction<br/>Python · TensorFlow"]
      GSFDB[("GSF-DB-001<br/>PostgreSQL")]
    end
  end
  subgraph DEVOPS["Outils DevOps · 4 VM"]
    GIT["INT-GIT · GitLab"]
    JEN["INT-JEN · Jenkins"]
    ART["INT-ART · Artifactory"]
    ANS["INT-ANS · Ansible"]
  end
  subgraph ABS["Absents de l'inventaire"]
    INTEG["environnement d'intégration"]
    SUP["monitoring"]
    SAV["backup"]
  end
  USERS --> PROD
  WFR --> GSF
  WFR --> GSL
  GSFF -- "API REST" --> GSFB1
  GSFB1 -- "API interne" --> GSFB2
  GSFB1 --> GSFDB
  GSFB2 --> GSFDB
  GSLF -- "API REST" --> GSLB1
  GSLB1 --> GSLB2
  GSLB1 --> GSLDB
  GSLB2 --> GSLDB
  GSLB2 -- "notifications" --> GSLR
  GIT -- "pipelines" --> JEN
  JEN <-- "artifacts" --> ART
  ANS -- "configuration" --> ART
  ART -.-> INTEG
  ART -.-> PROD
  classDef default fill:#ffffff,stroke:#374151,color:#1f2937
  classDef spof fill:#fde2e1,stroke:#b42318,stroke-width:3px,color:#1f2937
  classDef absent fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-dasharray:4 4
  classDef doute fill:#fef3c7,stroke:#b45309,color:#1f2937
  class WFR spof
  class INTEG,SUP,SAV absent
  class GSLR,ANS doute
  style PROD fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style GSF fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style GSL fill:#ffffff,stroke:#9ca3af,color:#1f2937
  style DEVOPS fill:#f9fafb,stroke:#6b7280,color:#1f2937
  style ABS fill:#ffffff,stroke:#6b7280,color:#1f2937,stroke-dasharray:4 4
```

**Légende.**

| Repère | Signification |
|---|---|
| Cadre rouge épais | Single point of failure (SPOF) : sa panne arrête tout |
| Fond jaune, cadre orange | Rôle incohérent ou non documenté |
| Cadre gris en pointillés | Élément absent de l'inventaire |
| Flèche en pointillés | Installation manuelle (S08 et S11) |
| Flèche pleine | Échange de données ou d'artifacts |

**Description du schéma.** Les utilisateurs passent tous par l'API gateway
WFR-001. Dans GlossaFlow, l'interface React appelle le service principal
Node.js, qui confie la traduction au moteur Python ; les deux services
utilisent la base PostgreSQL. Dans GlossaLearn, l'interface Angular appelle
le service principal Java, qui obtient les exercices auprès d'un service
Python ; les deux services utilisent la base MongoDB, et le service des
exercices envoie des notifications vers Redis. Côté outils, GitLab déclenche
Jenkins, qui range les artifacts dans Artifactory ; Ansible n'est relié qu'à
Artifactory. Les artifacts sont ensuite installés à la main.

L'inventaire compte 14 machines, sans doute virtuelles, réparties sur
« seulement 4 serveurs physiques » (p. 4). L'annexe D détaille leurs
ressources et l'effet de chaque panne.

**Forces.**

- Couches et applications sont bien séparées.
- L'inventaire est précis et le nommage régulier : une bonne base pour
  décrire l'infrastructure sous forme de code.

**Points faibles.**

- **Aucune redondance** : chaque composant existe en un seul exemplaire.
- **Aucun lien automatisé** entre les outils DevOps et les serveurs.
- **Des éléments absents** : environnement d'intégration, monitoring et
  backup ne figurent pas dans l'inventaire.
- **Des documents incohérents** : la cartographie annonce des integration
  tests automatiques, le schéma organisationnel les montre manuels.

**Risques.**

- **Arrêt général** si l'API gateway ou un serveur physique tombe ; une panne
  de serveur a déjà coûté 90 minutes (p. 8).
- **Perte de données**, déjà arrivée deux fois (p. 4 et 5).
- **Saturation pendant les pics** : 30 s de réponse pour 5 s visées et 85 %
  de disponibilité ont coûté 5 % des abonnements du trimestre (p. 3).

**État visé**, à la fin du jalon J3 du calendrier (proposition de processus,
section 4.4). Les choix d'outils sont justifiés en section 4 ; le
[document technique](02-document-technique.md) détaille l'architecture
(section 2.4).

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
l'inventaire actuel. Fond blanc : élément existant ; « 001 et 002 » signale
un deuxième exemplaire.

**Description du schéma.** Les utilisateurs arrivent sur une API gateway
doublée. Chaque service des deux applications existe en deux exemplaires ;
PostgreSQL est répliqué et MongoDB compte trois membres. GitLab porte le
code, la CI et les paquets. Un runner construit, teste et envoie le code à
SonarQube. Ansible installe les paquets en intégration, puis en production.
La production envoie ses métriques et ses logs au serveur de monitoring. Les
bases sont sauvegardées sur un serveur dédié, avec une copie chiffrée hors
ligne sur un autre site.

| Constat actuel | État visé |
|---|---|
| Un seul exemplaire de chaque composant | Deux exemplaires, sur des serveurs physiques différents, si leur capacité le permet |
| Aucun lien entre les outils et les serveurs | Ansible installe, lancé par le pipeline |
| Jenkins et Artifactory à côté de GitLab | GitLab porte le code, la CI et les paquets |
| Intégration absente de l'inventaire | Environnement d'intégration configuré comme la production |
| Ni monitoring ni backup inventoriés | Un serveur pour chacun, et une copie hors ligne |

## 3. Analyse des besoins et des problématiques

### 3.1 Besoins des équipes Dev et Ops, priorisés

**En bref.** Quatorze besoins, dont cinq indispensables (B1 à B5).

Un besoin **fonctionnel** décrit ce que les équipes ou les clients doivent
pouvoir faire ; un besoin **technique**, la capacité du système qui le
permet. Les priorités suivent la méthode
[MoSCoW](https://www.agilebusiness.org/resource/what-is-moscow-prioritization/) :
un besoin est *Must* si aucun contournement n'existe ; sinon, il est *Should*
ou *Could*. Les *Must* représentent 51 % de la charge estimée, sous le seuil
conseillé d'environ 60 % (document technique, section 4.3).

| N° | Besoin | Exprimé par | Type | Origine | Priorité |
|---|---|---|---|---|---|
| B1 | Livrer du commit à la production sans transmission manuelle | Dev et Ops | Fonctionnel | F1, F2, F3 | Must |
| B2 | Trouver les défauts avant la production, par des tests automatiques | Dev | Technique | F4, F10 | Must |
| B3 | Détecter failles, composants obsolètes et secrets à chaque changement | Dev et Ops | Technique | 15 failles critiques (p. 4) ; sections 2.3 et 2.4 | Must |
| B4 | Restaurer les données vite et presque sans perte | Ops et direction | Fonctionnel | F8 ; aucun backup décrit | Must |
| B5 | Voir l'état du SI en un seul endroit et être alerté avant les clients | Ops | Fonctionnel | F7 | Must |
| B6 | Partager un même dépôt Git pour le code, les scripts et la configuration | Ops | Technique | Scripts hors de Git (p. 7) | Should |
| B7 | Remplacer les cinq approbations par des contrôles et une revue selon le risque | Dev et Ops | Fonctionnel | F5 | Should |
| B8 | Absorber les pics de charge | Direction et clients | Fonctionnel | GlossaLearn : 30 s de réponse, 85 % de disponibilité (p. 3) | Should |
| B9 | Disposer d'un chemin de hotfix court et tracé | Dev et Ops | Fonctionnel | F9 | Should |
| B10 | Des outils bien intégrés entre eux | Dev et Ops | Technique | F6 | Should |
| B11 | Monter en compétences : tests, IaC, cloud | Dev et Ops | Fonctionnel | 60 % peu à l'aise avec le cloud (p. 6) | Should |
| B12 | Rendre les deux applications accessibles et le vérifier à chaque livraison | Clients et direction | Fonctionnel | Section 3.4 | Should, avec une obligation légale |
| B13 | Réduire l'empreinte environnementale | Direction | Technique | Aucune mesure actuelle | Could |
| B14 | Préparer la cryptographie post-quantique | Ops et direction | Technique | Section 2.4 | Could |

**Laissés hors de cette étape** (*Won't have this time*) :

- la migration complète vers un cloud public : les équipes doivent d'abord
  être formées ;
- la réécriture du code pour accélérer la traduction : c'est un chantier de
  développement, que le monitoring (B5) aidera à cibler ;
- le meilleur niveau de DORA dès la première année : viser le progrès suffit.

### 3.2 Problématiques de productivité et de performance

Chaque problématique est une question à laquelle la conception doit
répondre.

| N° | Problématique | Constats | Besoins |
|---|---|---|---|
| P1 | Comment livrer plus vite et plus souvent ? | Déploiement en 8 h pour 2 h visées ; lead time de 34 h 30 ; cycle de mise à jour allongé de 3 à 5 jours (p. 8) | B1, B6, B7, B10 |
| P2 | Comment trouver les défauts et les failles avant la production ? | 40 % de tests automatisés ; 10 bugs critiques et 15 % des builds en erreur au dernier déploiement ; 15 failles critiques | B2, B3, B10 |
| P3 | Comment tenir les performances promises, même pendant les pics ? | GlossaFlow : 15 min par document pour 5 visées ; GlossaLearn : 30 s pour 5 s visées (p. 3) | B5, B8 |
| P4 | Comment détecter un incident en quelques minutes et le résoudre en une heure ? | Détection en 1 h, résolution en 4 h | B4, B5, B9 |
| P5 | Comment faire travailler Dev et Ops avec les mêmes outils ? | Scripts hors de Git ; 43 % du travail porté par deux personnes | B6, B11 |

### 3.3 Indicateurs de performance

**En bref.** Trois familles d'indicateurs : la livraison (DORA), les
objectifs du rapport annuel et le service rendu aux clients (SLO).

**Les 5 métriques DORA**, référence du secteur pour mesurer la livraison :

| Métrique | Ce qu'elle mesure | Aujourd'hui | Première cible |
|---|---|---|---|
| Deployment frequency | Nombre de déploiements sur une période | Non documentée | À fixer après la première mesure ; repère : un par semaine au moins (*high*) |
| Change lead time | Délai entre le commit et la production | 34 h 30 estimées, sans l'attente avant S03 | Moins d'un jour (*elite*) ; hypothèse à valider |
| Change fail rate | Part des déploiements qui demandent une correction immédiate | Non mesuré | Mesurer, puis réduire |
| Failed deployment recovery time | Temps pour rétablir le service après un déploiement raté | Non mesuré à part ; 4 h tous incidents confondus (p. 8) | 1 h, l'objectif de GlossaPro (p. 8) |
| Deployment rework rate | Part des déploiements non prévus, causés par un incident | Non mesuré | Mesurer, puis réduire |

Les niveaux *high* et *elite* viennent du rapport DORA 2024 (p. 13). GlossaPro
déploie déjà, mais ses documents ne disent pas à quel rythme : ce rythme se
relève d'abord dans l'historique, puis la cible se fixe avec la direction.
Sans valeur de départ, aucun progrès ne pourrait être prouvé.

**Objectifs de GlossaPro :**

| Indicateur | Aujourd'hui | Cible | Source |
|---|---|---|---|
| Durée d'un déploiement | 8 h | 2 h | p. 3 et 6 |
| Tests automatisés | 40 % | 80 % | p. 6 |
| Tâches de déploiement automatisées | 30 % | À fixer | p. 6 |
| Délai d'approbation | 24 h, parfois plus de 48 h | À fixer | p. 9 |
| Builds en erreur | 15 % au dernier déploiement | À fixer | p. 9 |
| Détection d'un incident | 1 h, dans deux cas | Quelques minutes (hypothèse) | p. 4 et 8 |
| Résolution d'un incident | 4 h | 1 h | p. 8 |
| RTO, durée d'interruption acceptée | 4 h constatées | 1 h (hypothèse) | p. 4-5 |
| RPO, données qu'on accepte de perdre | 3 % des transactions d'une journée | Environ 1 minute pour PostgreSQL ; à valider par la direction | p. 4-5 |

**Service rendu aux clients.** Un SLO (*Service Level Objective*) est la
valeur visée pour une mesure vue par l'utilisateur. Le rapport annuel en fixe
déjà trois (p. 3) :

- GlossaLearn disponible 99,5 % du temps, soit au plus 3 h 36 d'arrêt sur
  30 jours ;
- GlossaLearn répond en 5 s au plus, même pendant les pics ;
- GlossaFlow traite un document en 5 min au plus.

Tant que la marge de 3 h 36, appelée budget d'erreur, n'est pas consommée,
les équipes peuvent livrer ; ensuite, la fiabilité passe en premier.

### 3.4 Contraintes transverses : accessibilité, inclusion et écologie

**Accessibilité et inclusion des personnes en situation de handicap (PSH).**
Aucun document ne décrit l'état des deux applications : ni audit, ni
déclaration. Or la directive européenne sur l'accessibilité s'applique au
commerce en ligne depuis le 28/06/2025. GlossaLearn vend des abonnements en
ligne (hypothèse), y compris à des élèves ; GlossaPro dépasse le seuil de
10 personnes qui dispense les plus petites entreprises. La référence
française de contrôle est le RGAA 4.1.2 ; une version 5 est annoncée.

Recommandations :

1. **Mesurer** : un premier audit RGAA de GlossaLearn, puis de GlossaFlow.
2. **Empêcher les régressions** : un contrôle automatique dans le pipeline.
   Il ne trouve qu'une partie des défauts ; l'audit humain et les essais avec
   un lecteur d'écran restent nécessaires.
3. **Prévenir** : l'accessibilité dans les critères d'acceptation, et des
   développeurs frontend formés.
4. **Informer** : une déclaration d'accessibilité par application, et un
   moyen simple de signaler un problème.
5. **Inclure les équipes** : dashboards, procédures et documents internes
   accessibles aussi.

**Impact écologique.** Aucune consommation n'est mesurée. Les actions
retenues suivent le RGESN, référentiel français d'écoconception :

- mesurer d'abord la consommation des serveurs et la durée des pipelines ;
- dimensionner au plus juste, et réduire la capacité hors des pics ;
- arrêter l'environnement d'intégration hors des heures de travail ;
- limiter la durée de conservation des artifacts et des logs techniques ;
- réutiliser le cache de la CI.

## 4. Analyse des solutions technologiques

### 4.1 Méthode et critères

**En bref.** On part de l'existant ; un outil n'est changé que si un manque le
justifie, car le rapport annuel critique déjà la « multiplicité des outils »
(p. 9).

Chaque option reçoit une note de 1 à 5 sur cinq critères, multipliée par le
poids du critère
([matrice de décision de l'ASQ](https://asq.org/quality-resources/decision-matrix)).
Le total est sur 60. Quand deux totaux sont proches, le contexte tranche.

**Ces notes sont un jugement argumenté, pas une mesure.** Pour vérifier leur
solidité, les totaux ont été recalculés avec des poids égaux : chaque option
retenue reste première, dont deux à égalité (annexe E).

| Critère | Poids | Question posée |
|---|---|---|
| Réponse au besoin | 3 | Couvre-t-il le besoin de la section 3 ? |
| Intégration avec l'existant | 3 | Fonctionne-t-il avec GitLab, Ansible et les serveurs ? |
| Prise en main | 2 | Des débutants peuvent-ils l'utiliser ? |
| Coût et licence | 2 | Est-il open source, maintenu et peu coûteux ? |
| Sécurité et maintenance | 2 | Est-il corrigé régulièrement ? |

Un critère est éliminatoire : le code et les données des clients ne partent
pas chez un tiers sans garantie. Les notes par critère sont en annexe E.

### 4.2 Orchestrateur CI/CD (besoins B1 et B10)

| Option | Total | Forces | Limites |
|---|---|---|---|
| **GitLab CI** | **56** | Déjà inclus dans GitLab, édition gratuite comprise ; pipeline versionné avec le code | Jobs Jenkins à migrer ; runners à maintenir |
| Jenkins (en place, MIT) | 40 | Connu des équipes ; très extensible | Synchronisation fragile avec GitLab ; nombreux plugins à mettre à jour |
| GitHub Actions | 40 | Très répandu, bien documenté | Obligerait à déplacer aussi le code |

**Retenu : GitLab CI**, en remplacement progressif de Jenkins. Un outil de
moins supprime la synchronisation qui cause des erreurs de build. Le pipeline
de démonstration livré avec ce projet utilise GitHub Actions ; son
[README](../README.md) explique comment le transposer.

### 4.3 Contrôles de sécurité dans le pipeline (besoins B2 et B3)

Trois contrôles sont nécessaires : le code (SAST), les composants (SCA) et
les secrets.

| Option | Total | Forces | Limites |
|---|---|---|---|
| **SonarQube Community Build** (code, LGPL-3.0) | **51** | Qualité, sécurité et couverture des tests ; tous les langages de la stack | N'analyse que la main branch ; serveur à héberger |
| Semgrep Community Edition (code, LGPL-2.1) | 45 | Léger, règles lisibles | Ne suit pas les données d'un fichier à l'autre ; pas de couverture |
| **Trivy** (composants, Apache-2.0) | **51** | Un seul outil pour les dépendances, les images et l'IaC | Versions piégées en mars 2026 : à figer par digest |
| Grype (composants, Apache-2.0) | 47 | Spécialiste des failles connues | Ni IaC ni secrets |
| **gitleaks** (secrets, MIT) | **52** | Simple et rapide ; analyse tout l'historique | Ne dit pas si un secret est encore valide |
| TruffleHog (secrets, AGPL-3.0) | 51 | Vérifie si un secret est encore actif | Plus lourd à régler |

**Retenus : SonarQube Community Build, Trivy et gitleaks.** gitleaks et
TruffleHog sont presque à égalité ; la simplicité l'emporte, avec six
débutants dans les équipes. SonarQube Cloud est éliminé : le code serait
analysé chez un tiers.

### 4.4 Backup et restore (besoin B4)

| Option pour PostgreSQL | Total | Forces | Limites |
|---|---|---|---|
| **pgBackRest** (MIT) | **51** | Restaure à un instant précis ; chiffrement ; copie hors site | Plus long à configurer |
| Barman (GPL-3.0) | 49 | Mêmes fonctions principales | Configuration comparable, licence plus contraignante |
| pg_dump (fourni) | 46 | Très simple | Perd tout ce qui a changé depuis la dernière copie |

**Retenu : pgBackRest**, qui sauvegarde en continu : la perte visée est
d'environ une minute. Pour MongoDB, `mongodump` suffit au début ; Percona
Backup for MongoDB prend le relais quand la base est répliquée (B8).

**Où garder les copies.** La règle 3-2-1, conseillée par la CNIL : trois
copies, sur deux supports, dont une hors ligne.

| Copie | Emplacement | Protège contre |
|---|---|---|
| 1. Données en production | Serveur de la base | — |
| 2. Backup | Un autre serveur physique | Panne du serveur, suppression par erreur |
| 3. Copie chiffrée hors ligne | Support débranché, sur un autre site | Ransomware, incendie, vol |

Une réplication ne remplace pas un backup : une suppression par erreur y est
aussitôt recopiée. Les restores sont testés régulièrement.

### 4.5 Monitoring et alerting (besoin B5)

| Option | Total | Forces | Limites |
|---|---|---|---|
| **Prometheus et Grafana** (Apache-2.0, AGPL-3.0) | **53** | Standard du marché ; alertes, dashboards et suivi des SLO | Langage de requête à apprendre |
| Zabbix (AGPL-3.0) | 52 | Très adapté aux serveurs et au réseau | Moins adapté aux applications et aux SLO |
| VictoriaMetrics et Grafana (Apache-2.0, AGPL-3.0) | 49 | Compatible avec Prometheus ; prévu pour de gros volumes | Communauté plus petite ; alertes à ajouter |

**Retenu : Prometheus et Grafana**, avec Loki pour les logs. Pour
14 machines, l'outil le plus répandu suffit, et VictoriaMetrics pourrait le
remplacer plus tard en gardant la configuration et les dashboards. Si l'outil
actuel, non nommé, est déjà Zabbix, il peut être gardé pour les serveurs.

### 4.6 Registry d'artifacts (besoin B10)

| Option | Total | Forces | Limites |
|---|---|---|---|
| **Registries de GitLab** | **53** | Inclus ; Maven, npm, Python et images ; mêmes droits que le code | Artifacts existants à migrer |
| Artifactory (en place) | 46 | Connu ; très nombreux formats | Édition payante probable ; conflits avec GitLab et Jenkins (p. 9) |
| Harbor (Apache-2.0) | 41 | Très solide pour les images | Ne gère ni Maven, ni npm, ni Python |

**Retenu : les registries de GitLab.** Artifactory passe en lecture seule
après la dernière migration, puis son abonnement peut être arrêté.

### 4.7 Infrastructure as Code et configuration (besoin B6)

| Option | Total | Forces | Limites |
|---|---|---|---|
| **Ansible et OpenTofu** (GPL-3.0, MPL-2.0) | **51** | OpenTofu crée les machines, Ansible les configure ; open source | Un outil de plus ; utile seulement si l'infrastructure se pilote par API |
| Ansible seul (en place) | 50 | Déjà là ; configuration dans des fichiers versionnés | Peu adapté à la création des machines |
| Ansible et Terraform (BSL 1.1) | 47 | Mêmes forces techniques | Licence restrictive depuis 2023 |

**Retenu : Ansible tout de suite, OpenTofu ensuite.** La première étape place
les scripts des Ops dans Git, sous forme de playbooks. OpenTofu s'ajoute
quand les machines se pilotent par API.

### 4.8 Autres choix, en bref

| Sujet | Retenu | Écarté, et pourquoi |
|---|---|---|
| Secrets (B3) | Variables protégées de GitLab, puis OpenBao (MPL-2.0) | HashiCorp Vault : licence restrictive (BSL) |
| Hébergement (B8) | Composants doublés et répartition de charge sur les serveurs actuels | Kubernetes et cloud public : après la formation des équipes |
| Accessibilité (B12) | axe-core (MPL-2.0), avec un audit humain | pa11y : simple alternative, qui peut aussi utiliser axe-core |
| Cache de GlossaLearn | Valkey (BSD-3), version libre de Redis | Redis 8 : licences plus restrictives |
| Base de GlossaLearn | MongoDB, conservé : sa licence (SSPL) vise surtout ceux qui vendent MongoDB comme service (à faire valider) | FerretDB (Apache-2.0) : piste si la licence devenait un frein |
| Deux bases différentes | PostgreSQL et MongoDB, conservées | Une seule base : demanderait de modifier GlossaLearn, hors périmètre |

## 5. Conclusion

**Principaux constats.** Les briques de GlossaPro sont bonnes. Les difficultés
viennent de la manière de livrer et d'exploiter : des relais manuels entre
équipes, trois étapes automatisées sur onze, une sécurité contrôlée à la main,
aucun backup décrit et un monitoring limité.

**Priorités d'action.** Protéger d'abord, accélérer ensuite, transformer
enfin.

| Priorité | Action | Besoins | Outils |
|---|---|---|---|
| 1 | Corriger les 5 failles urgentes ; sortir les secrets des scripts | B3 | Variables protégées de GitLab, gitleaks |
| 1 | Mettre en place des backups et tester les restores | B4 | pgBackRest, mongodump, règle 3-2-1 |
| 1 | Centraliser le monitoring et les alertes | B5 | Prometheus, Grafana, Loki |
| 2 | Automatiser la chaîne ; une personne déclenche la production | B1, B2, B3 | GitLab CI, SonarQube, Trivy |
| 2 | Placer les scripts des Ops dans Git | B6 | Ansible |
| 2 | Remplacer les cinq approbations ; définir le chemin des hotfixes | B7, B9 | Merge request et pipeline de GitLab |
| 3 | Arrêter Jenkins et Artifactory | B10 | GitLab |
| 3 | Auditer l'accessibilité et la contrôler à chaque livraison | B12 | Audit RGAA, axe-core |
| 3 | Doubler les composants critiques | B8 | Ansible, répartition de charge |
| 4 | Piloter l'infrastructure par API ; coffre de secrets ; écologie ; inventaire cryptographique | B3, B6, B13, B14 | OpenTofu, OpenBao, RGESN |
| 1 à 4 | Former les équipes à chaque étape | B11 | — |

**Suite.** Le document technique détaille l'architecture, le pipeline, la
sécurité des données et le calendrier. La proposition de processus DevOps
décrit l'organisation, les quick wins, la formation et les critères de
réussite. Les hypothèses seront validées avec le responsable infrastructure
avant la mise en œuvre.

## Annexes

### Annexe A. Chaîne de livraison : hypothèses et réparation après incident

**Hypothèses de calcul.**

- Les deux attentes sont placées juste avant S11. Le rapport annuel parle de
  validations « avant le déploiement en production » ; leur place exacte
  n'est pas documentée, mais elle ne change pas le total.
- Les durées sont des moyennes, et les autres attentes ne sont pas chiffrées :
  le lead time réel est au moins égal à l'estimation.
- L'attente entre le commit (S02) et la préparation de la release (S03)
  n'est pas documentée : l'estimation ne couvre donc qu'une partie du change
  lead time de [DORA](https://dora.dev/guides/dora-metrics/).
- L'analyse vient des documents. Elle est à confirmer en atelier avec les
  équipes, comme le conseille le
  [guide DORA](https://dora.dev/guides/value-stream-management/).

**Réparation après incident** (*recovery value stream*). Les documents ne la
décrivent pas étape par étape, mais donnent ces chiffres :

| Phase | Donnée du rapport annuel |
|---|---|
| Détection | Environ 1 h, pour une attaque DDoS et pour la panne d'un serveur |
| Interruption | 1 h (attaque), 90 min (serveur), 2 h (GlossaLearn, environ 15 % des utilisateurs actifs) |
| Résolution | 4 h en moyenne pour 1 h visée ; 30 % plus longue à cause des conflits entre outils |
| Restore | 4 h après un incident matériel, avec 3 % des transactions des dernières 24 h perdues |
| Défauts après release | 10 bugs critiques, corrigés en urgence |
| Chemin d'un hotfix | Non documenté |

La moyenne de 4 h porte sur tous les incidents, même sans changement de code.
DORA mesure plus précisément le temps de rétablissement après un déploiement
raté, que GlossaPro ne distingue pas encore.

### Annexe B. Versions et fins de support

Aucun document ne donne les versions utilisées chez GlossaPro, ni l'édition de
GitLab et d'Artifactory, ni le produit utilisé comme API gateway. Le tableau
indique la version à viser, à confirmer par un inventaire réel. Versions
relevées le 23/12/2026.

| Composant | Machine | Dernière version | Version recommandée | Fin de support | Licence |
|---|---|---|---|---|---|
| Java (JDK) | GSL-BACK-001 | 27.0.1 (non LTS : 6 mois de support) | 25 LTS (Eclipse Temurin) | 30/09/2033 | GPL v2 avec exception (OpenJDK) ; Temurin gratuit |
| Spring Boot | GSL-BACK-001 | 4.2.1 | 4.2 (Java 17 à 27) | 31/12/2027 (support gratuit) | Apache 2.0 |
| Angular | GSL-FRONT-001 | 22.3.4 | 22 | 30/06/2028 | MIT |
| Node.js | GSF-BACK-001 | 26.15.1 | 26 LTS | 30/04/2029 | MIT |
| React | GSF-FRONT-001 | 19.3.1 | 19 | Aucune date publiée ; failles corrigées sur toutes les versions majeures touchées | MIT |
| Python | GSF-BACK-002, GSL-BACK-002 | 3.15.3 | 3.14 (la plus récente acceptée par TensorFlow) | 31/10/2030 | PSF |
| TensorFlow | GSF-BACK-002 | 2.22.1 (22/12/2026) | 2.22 | Aucune date trouvée | Apache 2.0 |
| Flask | GSL-BACK-002 | 3.1.3 | 3.1 | Seule la dernière version reçoit des correctifs | BSD 3 |
| PostgreSQL | GSF-DB-001 | 19.0 (19/11/2026) | 18, puis 19 après ses premières versions correctives | 14/11/2030 (18) | PostgreSQL (open source) |
| MongoDB | GSL-DB-001 | 9.0.9 | 9.0 | 31/10/2031 | SSPL (édition Community) |
| Redis | GSL-RED-001 | 8.12.2 | 8.12 | Aucune date publiée | Depuis Redis 8 : au choix RSALv2, SSPLv1 ou AGPLv3 ; BSD jusqu'à la 7.2 |
| GitLab | INT-GIT | 19.7.0 | 19.7, à mettre à jour chaque mois | 18/03/2027 | MIT (Community Edition) ; propriétaire pour les fonctions de l'Enterprise Edition |
| Jenkins | INT-JEN | 2.596 (hebdomadaire) | 2.580 LTS | Jusqu'à la ligne LTS suivante | MIT |
| Artifactory | INT-ART | 7.173.18 | 7.173 | 26/04/2028 | Propriétaire ; l'édition gratuite (OSS) ne gère que Maven, Gradle, Ivy, SBT et Generic |
| Ansible | INT-ANS | ansible-core 2.22.1 | ansible-core 2.22 | 31/05/2028 | GPL v3 |

Les composants dépendent les uns des autres : TensorFlow 2.22 n'accepte pas
encore Python 3.15, et Spring Boot 4.2 demande au moins Java 17.

### Annexe C. Sécurité : références et menace post-quantique

| Domaine | Référence | Ce qu'elle demande |
|---|---|---|
| Tests de sécurité | RGPD, art. 32 | Tester « régulièrement » l'efficacité des mesures |
| Tests de sécurité | ANSSI, mesure 38 ; guide start-up, fiche 6 ; fiche DevSecOps | Audits réguliers ; SAST, SCA, SBOM et secrets contrôlés dans la CI/CD |
| Mises à jour | ANSSI, mesures 34 et 35 | Inventaire, suivi des mises à jour et des fins de support |
| Secrets | OWASP, CICD-SEC-6 ; ANSSI, fiche DevSecOps | Détecter, limiter à chaque pipeline, renouveler ; un gestionnaire par environnement |
| Backup | RGPD, art. 32 ; ANSSI, mesure 37 et fiche « IT backup » | Rétablir les données à temps ; tester ; garder une copie hors ligne |
| Logs | ANSSI, mesure 36 | Garder les événements critiques au moins un an |
| Violation de données | RGPD, art. 33 | Prévenir la CNIL dans les 72 h |
| Données personnelles | RGPD, art. 25 | Protéger dès la conception |
| Chiffrement | RGPD, art. 32 ; ANSSI, 2023 | Chiffrer ; intégrer la menace quantique à l'analyse de risque |

**Menace post-quantique.** Des données chiffrées peuvent être copiées
aujourd'hui, puis déchiffrées plus tard (« store now, decrypt later »).
L'ANSSI recommande des solutions hybrides pour les données à protéger au-delà
de 2030. La feuille de route européenne vise la protection des données à
risque élevé, confidentielles dix ans ou plus, d'ici fin 2030. La durée de
confidentialité des textes de GlossaFlow n'est pas connue : le risque reste à
évaluer.

### Annexe D. Inventaire du SI et effet des pannes

**Ressources par zone** (cartographie, p. 4 et 5) :

| Zone | Machines | Processeurs virtuels | Mémoire | Disque SSD |
|---|---|---|---|---|
| Outils DevOps (INT-GIT, INT-JEN, INT-ART, INT-ANS) | 4 | 14 | 44 Go | 370 Go |
| Couche web (WFR-001) | 1 | 2 | 8 Go | 30 Go |
| GlossaFlow (GSF-FRONT-001 à GSF-DB-001) | 4 | 14 | 72 Go | 750 Go |
| GlossaLearn (GSL-FRONT-001 à GSL-RED-001) | 5 | 16 | 80 Go | 800 Go |
| **Total** | **14** | **46** | **204 Go** | **1 950 Go** |

Hypothèse : ces machines sont virtuelles et réparties sur les 4 serveurs
physiques ; leur répartition n'est pas documentée.

**Dépendances** (cartographie, p. 4 et 6) :

| Composant | Appelle | Effet d'une panne |
|---|---|---|
| WFR-001, API gateway | GSF-FRONT-001, GSL-FRONT-001 | GlossaFlow et GlossaLearn deviennent inaccessibles |
| GSF-FRONT-001, interface | GSF-BACK-001 | GlossaFlow devient inaccessible |
| GSF-BACK-001, service principal | GSF-BACK-002, GSF-DB-001 | GlossaFlow ne fonctionne plus |
| GSF-BACK-002, moteur de traduction | GSF-DB-001 | Plus aucune traduction ; le dépôt de documents reste possible |
| GSF-DB-001, base PostgreSQL | — | GlossaFlow ne fonctionne plus |
| GSL-FRONT-001, interface | GSL-BACK-001 | GlossaLearn devient inaccessible |
| GSL-BACK-001, service principal | GSL-BACK-002, GSL-DB-001 | GlossaLearn ne fonctionne plus |
| GSL-BACK-002, service des exercices | GSL-DB-001, GSL-RED-001 | Plus d'exercices |
| GSL-DB-001, base MongoDB | — | Progression et exercices indisponibles |
| GSL-RED-001, cache Redis | — | Notifications interrompues (effet exact non documenté) |
| Outils DevOps (GitLab, Jenkins, Artifactory) | entre eux | Les applications tournent toujours, mais aucune livraison n'est possible, pas même un hotfix |
| Serveurs physiques (4) | — | Répartition non documentée : la panne d'un serveur peut arrêter plusieurs composants à la fois |

### Annexe E. Comparaison des outils : notes et précisions

**Notes par critère.** Chaque note va de 1 à 5 ; le poids est indiqué en tête
de colonne.

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| Jenkins | 4 | 2 | 3 | 5 | 3 | 40 |
| GitLab CI | 5 | 5 | 4 | 5 | 4 | 56 |
| GitHub Actions | 5 | 1 | 4 | 3 | 4 | 40 |
| SonarQube Community Build | 5 | 4 | 4 | 4 | 4 | 51 |
| Semgrep Community Edition | 3 | 4 | 3 | 5 | 4 | 45 |
| Trivy | 5 | 4 | 4 | 5 | 3 | 51 |
| Grype | 3 | 4 | 4 | 5 | 4 | 47 |
| gitleaks | 4 | 4 | 5 | 5 | 4 | 52 |
| TruffleHog | 5 | 4 | 4 | 4 | 4 | 51 |
| pg_dump | 2 | 4 | 5 | 5 | 4 | 46 |
| pgBackRest | 5 | 4 | 3 | 5 | 4 | 51 |
| Barman | 5 | 4 | 3 | 4 | 4 | 49 |
| Prometheus et Grafana | 5 | 4 | 3 | 5 | 5 | 53 |
| VictoriaMetrics et Grafana | 5 | 4 | 3 | 4 | 4 | 49 |
| Zabbix | 4 | 4 | 4 | 5 | 5 | 52 |
| Artifactory | 5 | 3 | 5 | 2 | 4 | 46 |
| Registries de GitLab (paquets et containers) | 4 | 5 | 4 | 5 | 4 | 53 |
| Harbor | 2 | 3 | 3 | 5 | 5 | 41 |
| Ansible seul | 3 | 5 | 4 | 5 | 4 | 50 |
| Ansible et OpenTofu | 5 | 4 | 3 | 5 | 4 | 51 |
| Ansible et Terraform | 5 | 4 | 3 | 3 | 4 | 47 |

**Solidité des choix.** Avec des poids égaux pour les cinq critères, les
options retenues restent premières. Deux sont à égalité, et le contexte les
départage :

- Prometheus et Grafana avec Zabbix (22 sur 25) : les deux applications ont
  besoin de suivre des SLO ;
- Ansible et OpenTofu avec Ansible seul (21 sur 25) : c'est pourquoi Ansible
  commence seul, et OpenTofu vient plus tard.

**Backup en continu de PostgreSQL.** PostgreSQL écrit chaque modification dans
un journal, le WAL (*Write-Ahead Log*). pgBackRest archive ce journal entre
deux backups complets, sans recopier toute la base.

- Le réglage `archive_timeout` limite l'âge des données non archivées. La
  documentation de PostgreSQL juge raisonnable une valeur d'environ une
  minute.
- Si l'archivage échoue, le disque peut se remplir : une alerte est
  nécessaire.
- Percona Backup for MongoDB suit le même principe, par tranches de
  10 minutes par défaut. Il demande que la réplication soit activée.

**Monitoring : qui fait quoi ?**

| Étape | Outil retenu | Autres outils étudiés |
|---|---|---|
| Collecter sur les serveurs | Grafana Alloy (Apache-2.0) | OpenTelemetry Collector (Apache-2.0) ; Telegraf (MIT) |
| Stocker les métriques, calculer les alertes | Prometheus | VictoriaMetrics |
| Envoyer les alertes | Alertmanager (Apache-2.0) | — |
| Stocker les logs | Loki (AGPL-3.0) | VictoriaLogs (Apache-2.0) |
| Afficher | Grafana | — |

Prometheus ne garde que 15 jours de métriques par défaut. La durée proposée
est de 13 mois, pour comparer un mois à celui de l'année précédente (document
technique, section 5.5).

### Annexe F. Sources

**Documents de GlossaPro** : rapport annuel, schéma organisationnel,
cartographie du SI.

**Livraison et organisation**

- DORA : [métriques](https://dora.dev/guides/dora-metrics/),
  [value stream management](https://dora.dev/guides/value-stream-management/),
  [approbation des changements](https://dora.dev/capabilities/streamlining-change-approval/),
  [rapport 2024](https://dora.dev/research/2024/dora-report/) (p. 13-14).
- Google, [Service Level Objectives](https://sre.google/sre-book/service-level-objectives/).
- NIST SP 800-34 Rev. 1, plan de continuité (RTO et RPO).
- DSDM, [priorités MoSCoW](https://www.agilebusiness.org/resource/what-is-moscow-prioritization/) ;
  ASQ, [matrice de décision](https://asq.org/quality-resources/decision-matrix).

**Sécurité et données**

- CNIL : [RGPD](https://www.cnil.fr/fr/reglement-europeen-protection-donnees),
  [sauvegarder](https://www.cnil.fr/fr/securite-sauvegarder-et-prevoir-la-continuite-dactivite).
- ANSSI : [guide d'hygiène informatique](https://cyber.gouv.fr/publications/guide-dhygiene-informatique)
  (v2.0, 2017) ; guide de cybersécurité à l'usage des start-up du numérique
  (février 2026) ; fiches « Back to basics » DevSecOps (2024) et IT backup
  (2023) ; position sur la cryptographie post-quantique (2023).
- OWASP, [CICD-SEC-6](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-06-Insufficient-Credential-Hygiene).
- Union européenne,
  [feuille de route post-quantique](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography)
  (v1.1, 2025).
- Aqua Security,
  [attaque de Trivy en mars 2026](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know)
  (CVE-2026-33634).

**Accessibilité et écologie**

- [RGAA 4.1.2](https://accessibilite.numerique.gouv.fr/) et
  [annonce du RGAA 5](https://design.numerique.gouv.fr/articles/2026-03-02-rgaa5/).
- DGCCRF,
  [directive « Accessibilité »](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/professionnels-vos-produits-et-services-doivent-etre-conformes-la-directive-accessibilite) ;
  Code de la consommation, article L412-13.
- GOV.UK,
  [limites des contrôles automatiques](https://www.gov.uk/guidance/public-sector-website-and-mobile-application-accessibility-monitoring).
- Arcep,
  [RGESN 2024](https://www.arcep.fr/actualites/actualites-et-communiques/detail/n/environnement-rgesn-170524.html).

**Versions et licences**

- [endoflife.date](https://endoflife.date/) ; dépôts officiels des projets ;
  PyPI pour [TensorFlow](https://pypi.org/project/tensorflow/) et
  [Flask](https://pypi.org/project/Flask/).
- Politiques de versions de [Pallets](https://palletsprojects.com/versions) et
  de [React](https://react.dev/community/versioning-policy) ;
  [prérequis de Spring Boot](https://docs.spring.io/spring-boot/system-requirements.html).
- JFrog,
  [éditions d'Artifactory](https://docs.jfrog.com/installation/docs/feature-comparison-matrix-for-self-mangaged-jpds).

**Outils comparés**

- GitLab : [paquets](https://docs.gitlab.com/user/packages/package_registry/),
  [containers](https://docs.gitlab.com/user/packages/container_registry/),
  [SAST](https://docs.gitlab.com/user/application_security/sast/),
  [secrets](https://docs.gitlab.com/user/application_security/secret_detection/pipeline/).
- [Limites de Semgrep Community](https://docs.semgrep.dev/semgrep-code/semgrep-pro-engine-intro).
- PostgreSQL :
  [archivage continu](https://www.postgresql.org/docs/current/continuous-archiving.html),
  [réglages du WAL](https://www.postgresql.org/docs/current/runtime-config-wal.html) ;
  [pgBackRest](https://pgbackrest.org/user-guide.html).
- Percona Backup for MongoDB :
  [versions](https://docs.percona.com/percona-backup-mongodb/details/versions.html),
  [restauration à un instant précis](https://docs.percona.com/percona-backup-mongodb/features/point-in-time-recovery.html).
- [Prometheus](https://prometheus.io/docs/prometheus/latest/storage/),
  [VictoriaMetrics](https://docs.victoriametrics.com/victoriametrics/single-server-victoriametrics/),
  [Grafana Alloy](https://grafana.com/docs/alloy/latest/),
  [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) ;
  [projets de la CNCF](https://www.cncf.io/projects/).

Sources consultées du 12 au 15/12/2026.
