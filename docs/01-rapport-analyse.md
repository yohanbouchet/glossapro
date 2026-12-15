# Rapport d'analyse

GlossaPro — transformation DevOps · Brouillon

## Synthèse pour la direction

**Le constat.** Les technologies de GlossaPro sont actuelles et
maintenues ; ce qui freine, c'est la façon de livrer.

- Livraison lente et manuelle : un deployment prend 8 h au lieu des 2 h
  visées ; environ 70 % des tâches de deployment sont manuelles ; une
  modification met en moyenne environ 34 h à atteindre la production,
  dont 24 h d'approbation par cinq personnes.
- Qualité insuffisante : 40 % des tests sont automatisés (objectif :
  80 %) ; 10 bugs critiques ont été découverts en production au dernier
  deployment.
- Sécurité contrôlée trop tard : 15 failles critiques, dont 5 urgentes,
  trouvées par des tests manuels.
- Fiabilité : un incident est détecté après une heure et résolu en 4 h
  (objectif : 1 h) ; 3 % des transactions d'une journée ont déjà été
  perdues, et aucun backup n'est décrit.
- Effet sur les clients : disponibilité de GlossaLearn tombée à 85 %
  pendant une campagne (objectif : 99,5 %) et 5 % des abonnements du
  trimestre perdus ; réclamations sur GlossaFlow en hausse de 25 %.

**Les causes.** Des équipes Dev et Ops qui se transmettent le travail
par messages, une équipe d'intégration de deux personnes qui porte 43 %
du travail de la chaîne de livraison, et des outils mal reliés entre eux
(15 % des builds en erreur).

**Les cinq besoins indispensables.** Livrer sans transmission manuelle ;
tester automatiquement ; contrôler la sécurité à chaque changement ;
sauvegarder et restaurer de façon testée ; surveiller tout le SI depuis
un seul endroit.

**Les choix recommandés.** Faire de GitLab, déjà en place, la plateforme
unique : il porte le pipeline et le stockage des artifacts, à la place
de Jenkins et d'Artifactory, ce qui réduit le nombre d'outils. Ajouter
des outils open source et maintenus là où il manque une fonction :
SonarQube, Trivy et gitleaks pour la sécurité ; pgBackRest pour les
backups ; Prometheus, Grafana et Loki pour le monitoring. Placer la
configuration des serveurs dans Git avec Ansible, déjà en place.

**La méthode.** Une transformation progressive, adaptée à une entreprise
en croissance : d'abord ce qui protège (sécurité, backups, monitoring),
puis ce qui accélère (pipeline automatisé), enfin ce qui demande une
montée en compétences (cloud, Kubernetes). Les progrès se mesurent avec
les 5 métriques DORA et les objectifs que GlossaPro s'est déjà fixés.

**Les obligations à respecter.** Le RGPD (protection des données dès la
conception, restauration « dans des délais appropriés ») et
l'accessibilité numérique, obligatoire pour la vente en ligne depuis le
28/06/2025.

## 1. Introduction

<!-- Consigne du modèle : présenter le contexte du projet et les objectifs
de ce rapport ; décrire brièvement le périmètre analysé, les parties
prenantes concernées, et ce que ce document apporte comme éclairage pour la
suite de la transformation DevOps. À rédiger en dernier. -->

**Contexte.** GlossaPro édite deux logiciels : GlossaFlow, une solution
de traduction automatique, et GlossaLearn, un logiciel d'apprentissage
des langues. Sa croissance rapide a mis en évidence des retards de
livraison, des pannes et des failles de sécurité, que le rapport annuel
chiffre. La direction technique a engagé une transformation DevOps et
demande d'abord un état des lieux.

**Objectifs du rapport.** Évaluer les processus et les pratiques
actuels, identifier et prioriser les besoins des équipes, et comparer les
solutions qui peuvent y répondre. Le rapport sert de base commune à la
direction et aux équipes : il ne décrit pas encore la mise en œuvre.

**Périmètre analysé.**

- Inclus : la chaîne de livraison, du ticket à la production ;
  l'organisation des équipes Dev et Ops ; la stack technique et ses
  versions ; la sécurité et la gestion des données ; la cartographie du
  SI et les dépendances entre composants ; l'accessibilité et l'impact
  écologique.
- Hors périmètre : le code des applications (les performances de
  traitement de GlossaFlow relèvent du développement) ; le budget
  détaillé, présenté dans le document technique.

**Parties prenantes.**

| Partie prenante | Rôle dans la transformation |
|---|---|
| Maryam Karim, CTO | Commanditaire ; valide les orientations et les priorités |
| Diego Mendez, responsable infrastructure | Responsable des quatre équipes ; référent technique du projet |
| Expert DevOps, rattaché à Diego Mendez | Auteur de ce rapport ; pilote la transformation |
| Équipe GlossaLearn (9 personnes) et équipe GlossaFlow (5 personnes) | Développent les applications ; premières utilisatrices du pipeline |
| Integration Team (2 personnes) et Production Team (3 personnes) | Déploient et exploitent aujourd'hui ; leur rôle évolue avec l'automatisation |
| Clients et utilisateurs, dont les élèves et les personnes en situation de handicap | Subissent les pannes et les lenteurs ; concernés par l'accessibilité |

**Sources et méthode.** L'analyse s'appuie sur les trois documents
fournis par la direction : le rapport annuel, le schéma organisationnel
et la cartographie du SI. La chaîne de livraison est analysée par un
value stream mapping ; les pratiques sont comparées à des références
reconnues (DORA, ANSSI, OWASP, NIST, RGPD, RGAA, RGESN) ; les solutions
sont comparées avec une matrice de décision pondérée. Quand une
information manque dans les documents, une hypothèse est écrite comme
telle, à faire valider avec le responsable infrastructure.

**Suite de la transformation.** Ce rapport prépare deux documents : le
document technique, destiné aux équipes DevOps (architecture IaC,
pipeline, gestion des données, plan de mise en œuvre), et la proposition
de processus DevOps, destinée à la direction et aux responsables
(organisation, rôles, accompagnement du changement, critères de
réussite).

## 2. Analyse de l'existant

<!-- Consigne du modèle : évaluation structurée des processus et pratiques
DevOps actuels ; pour chaque domaine : forces, points faibles, risques.
Axes : processus CI/CD (outillage, fréquence des deployments, taux
d'erreur) ; organisation des équipes (coordination Dev / Ops, silos) ;
stack technologique ; pratiques de sécurité et de gestion des données ;
cartographie du SI et état des dépendances entre composants. -->

### 2.1 Processus CI/CD : la chaîne de livraison actuelle

**Méthode.** Le processus de livraison a été analysé par un value stream
mapping (VSM), méthode issue du Lean
que DORA recommande pour améliorer la livraison logicielle
([guide DORA *Value stream management*](https://dora.dev/guides/value-stream-management/)).
Le schéma reprend les onze étapes du schéma organisationnel (S01 à S11) et
y ajoute les deux attentes chiffrées par le rapport annuel. Chaque case
indique l'acteur, le type d'étape (manuelle ou automatique) et son temps de
traitement, c'est-à-dire le temps pendant lequel quelqu'un, ou un outil,
travaille réellement.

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
    S08["S08 · Integration Team<br/>Deployment en intégration<br/>MANUEL · 1 h"]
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

**Description du schéma.** La chaîne compte onze étapes en trois phases.
Phase 1, développement et CI (Continuous Integration) : le Product Owner
crée un ticket Jira (S01), le développeur code dans GitLab (S02), puis
prépare la release à la main (S03, 1 h) ; Jenkins construit le code (S04,
30 min), lance les unit tests (S05, 1 h) et publie l'artifact sur
Artifactory (S06, 30 min). Phase 2, tests en integration environment :
le développeur prévient l'Integration Team (S07, 15 min), qui fait le
deployment de l'application (S08, 1 h) puis la teste (S09, 2 h) ; en cas
d'échec, le travail retourne au développeur (S02). Phase 3, passage en
production : l'Integration Team prévient la Production Team (S10, 15 min)
; la demande attend des validations manuelles (3 h en moyenne) et l'accord
de cinq personnes (24 h en moyenne) ; la Production Team fait enfin la
release en production (S11, 1 h). Seules les étapes S04 à S06 sont
automatisées.

**Indicateurs de la chaîne.**

| Indicateur | Valeur | Calcul et source |
|---|---|---|
| Étapes manuelles | 8 sur 11 (73 %) | Schéma organisationnel ; cohérent avec les 70 % de tâches de deployment non automatisées du rapport annuel |
| Process time, de S03 à S11 | 7 h 30, dont 5 h 30 manuelles et 2 h automatiques | Somme des durées du schéma organisationnel ; cohérent avec les 8 h de deployment du rapport annuel |
| Attentes documentées | 27 h en moyenne ; 54 h ou plus au pire | Rapport annuel : validations manuelles (3 h, jusqu'à 6 h) et approbations (24 h, parfois plus de 48 h) |
| Lead time estimé, de S03 à la production | Environ 34 h 30 en moyenne ; 61 h 30 ou plus au pire | Process time + attentes |
| Flow efficiency | Environ 22 % en moyenne ; 12 % au pire | Process time ÷ lead time × 100 |

**Hypothèses et limites.**

- Les deux attentes sont placées juste avant S11 : le rapport annuel situe
  les validations « avant le déploiement en production », et les
  approbations portent sur les « demandes de déploiement ». Leur place
  exacte n'est pas documentée (le même rapport indique aussi que « chaque
  étape du processus de livraison implique une validation manuelle ») ;
  elle ne change pas l'estimation du lead time, car les attentes
  s'additionnent.
- Ces attentes s'ajoutent aux durées des étapes, que le schéma
  organisationnel donne sans les inclure.
- Les durées sont des moyennes, et les autres attentes entre étapes ne
  sont pas chiffrées : le lead time réel est donc au moins égal à
  l'estimation. Le guide DORA indique qu'une faible précision des données
  suffit en général pour une première cartographie.
- Le change lead time de DORA va « du commit dans le gestionnaire de
  versions au déploiement en production » ([métriques
  DORA](https://dora.dev/guides/dora-metrics/)). Il n'est pas mesuré chez
  GlossaPro, et l'estimation ci-dessus n'en couvre qu'une partie :
  l'attente entre le commit (S02) et la préparation de la release (S03)
  n'est pas documentée.
- La cartographie a été établie à partir des documents, sans atelier avec
  les équipes. DORA recommande de la construire avec une équipe
  transverse : elle sera à confirmer en atelier au lancement de la
  transformation.

**Recovery value stream.** Le guide DORA conseille de cartographier aussi
le recovery value stream (chaîne de réparation après incident) : le chemin
suivi entre la détection d'un incident et le retour à un service normal.
Il se rattache aux indicateurs de stabilité de DORA, dont le change fail
rate et le failed deployment recovery time (temps de rétablissement après
un deployment raté). Les documents ne le décrivent pas étape par étape,
mais le rapport annuel donne les données suivantes.

| Phase | Donnée disponible (rapport annuel) |
|---|---|
| Détection | Environ 1 h : une attaque par déni de service (DDoS) et la panne d'un serveur n'ont été détectées qu'après une heure ; aucun dashboard centralisé |
| Interruption de service | 1 h (attaque), 90 min (panne d'un serveur), 2 h (panne de GlossaLearn, environ 15 % des utilisateurs actifs touchés, avec perte de données) |
| Résolution | 4 h en moyenne, pour un objectif de 1 h ; durée allongée de 30 % par les conflits entre GitLab, Jenkins et Artifactory |
| Restore des données | 4 h après un incident matériel, avec 3 % des transactions des dernières 24 h perdues |
| Défauts après release | 10 bugs critiques après le dernier deployment, corrigés en urgence |
| Chemin d'un hotfix | Non documenté |

Deux remarques :

- Le temps moyen de résolution (4 h) porte sur tous les incidents, y
  compris ceux qui ne demandent aucune modification du code (attaque,
  panne matérielle). DORA mesure plus précisément le failed
  deployment recovery time, que GlossaPro ne distingue pas.
- Le chemin d'un hotfix pose problème dans les deux cas
  possibles : s'il passe par les validations et les cinq approbations, il
  attend environ 27 h ; s'il les contourne, il échappe aux contrôles de la
  chaîne. Ce point est à clarifier avec le responsable infrastructure.

**Points de friction.** Ceux de la chaîne de livraison sont classés selon
les catégories du guide DORA : attentes, handoffs entre équipes,
bottlenecks, auxquels s'ajoutent les tâches manuelles répétitives et
le rework (travail à refaire). Ceux du recovery value
stream portent sur la détection, le recovery et la traçabilité.

| N° | Point de friction | Catégorie | Preuve |
|---|---|---|---|
| F1 | Préparation manuelle de la release (guide d'installation, tags, changelog) | Tâche manuelle répétitive | S03, 1 h à chaque release |
| F2 | Handoffs entre équipes par notification manuelle | Handoff | S07 et S10 ; erreurs de communication : 4 h de retard au dernier deployment majeur (rapport annuel) |
| F3 | Deployment en intégration et release en production manuels | Tâche manuelle répétitive | S08 et S11, 1 h chacun |
| F4 | Integration tests manuels, en fin de chaîne | Bottleneck et rework | S09, 2 h ; retour à S02 en cas d'échec ; l'Integration Team (2 personnes) porte 3 h 15 des 7 h 30 de process time (43 %) |
| F5 | Validations manuelles et approbation par cinq personnes | Attente | Environ 27 h en moyenne (rapport annuel) |
| F6 | Synchronisation instable entre GitLab et Jenkins | Rework | 15 % des builds en erreur au dernier deployment (rapport annuel) |
| F7 | Détection tardive des incidents | Détection | Attaque et panne d'un serveur détectées après une heure ; aucun dashboard centralisé (rapport annuel) |
| F8 | Recovery lent | Recovery | 4 h en moyenne pour un objectif de 1 h ; restore des données en 4 h, avec 3 % de transactions perdues (rapport annuel) |
| F9 | Chemin des hotfixes non défini | Traçabilité et attente | Non documenté : environ 27 h d'attente par la chaîne normale, aucun contrôle en dehors |
| F10 | Défauts découverts en production | Rework | 10 bugs critiques après le dernier deployment ; 40 % des tests automatisés pour un objectif de 80 % (rapport annuel) |

**À retenir.** Le lead time vient surtout des attentes et des
handoffs entre équipes, pas du travail lui-même : environ 78 % du lead time
estimé est de l'attente. Seule la partie confiée à Jenkins (S04 à S06) est
automatisée, et l'Integration Team, avec deux personnes, concentre près de
la moitié du process time. Côté stabilité, un incident est détecté
au bout d'une heure environ et résolu en 4 h en moyenne, quatre fois
l'objectif, et le chemin d'un hotfix n'est pas défini.

### 2.2 Organisation des équipes

Les quatre équipes techniques (19 personnes) dépendent de Diego,
responsable infrastructure, lui-même rattaché à Maryam Karim, CTO
(schéma organisationnel, organigramme p. 2).

| Équipe | Côté | Effectif | Composition et niveaux | Compétences DevOps | Source |
|---|---|---|---|---|---|
| GlossaLearn | Dev | 9 | 2 UX designers, 3 backend (Java Spring Boot), 4 frontend (Angular) ; 1 expert, 4 confirmés, 4 débutants | « Limitées » | Schéma, p. 2 |
| GlossaFlow | Dev | 5 | 1 UX designer, 2 backend (Node.js), 2 frontend (React) ; 3 confirmés, 2 débutants | « Faibles » | Schéma, p. 2-3 |
| Integration Team | Ops | 2 | 2 confirmés ; deployment en intégration et integration tests | — | Schéma, p. 2-3 |
| Production Team | Ops | 3 | 1 expert, 2 confirmés ; release en production après notification | — | Schéma, p. 2-3 |

**Forces.**

- Les équipes Dev sont déjà organisées par produit (GlossaLearn,
  GlossaFlow), chacune avec ses UX designers, ses développeurs backend
  et frontend (schéma, p. 2) : c'est la base d'équipes capables de
  livrer leur produit de bout en bout.
- Dev et Ops ont le même responsable, Diego (organigramme, p. 2) :
  les arbitrages entre les deux côtés se font à un seul niveau.
- Les rôles de chaque équipe sont décrits (schéma, p. 3), et deux
  experts peuvent servir de référents : Ahmed (backend, GlossaLearn) et
  Mathieu (Production Team).
- La direction a elle-même identifié les problèmes d'organisation et
  prévoit de former les équipes à l'automatisation et au cloud (rapport
  annuel, p. 6 et 10).

**Points faibles.**

- **Silos entre Dev et Ops.** La collaboration est « insuffisante »
  (rapport annuel, p. 6). Le travail passe d'une équipe à l'autre par
  deux handoffs manuels, une notification « par e-mail ou via un autre
  canal de communication » (S07 et S10, schéma p. 7-8). Au dernier
  deployment majeur, des erreurs de communication ont ajouté 4 h de
  retard et 20 % de coûts opérationnels (rapport annuel, p. 6).
- **Un bottleneck humain.** L'Integration Team, avec deux personnes,
  porte 43 % du process time de la chaîne (section 2.1, F4).
- **Des compétences DevOps limitées côté Dev.** Les développeurs
  backend préparent les configurations de deployment sans bien maîtriser
  la CI/CD ; les développeurs frontend s'arrêtent aux tests locaux
  (schéma, p. 3). Seuls 40 % des tests sont automatisés, pour un objectif
  de 80 %, et 60 % des membres Dev et Ops ne maîtrisent pas pleinement
  les outils cloud (rapport annuel, p. 6).
- **Deux cultures techniques.** Les Devs travaillent dans Git, les Ops
  avec des scripts rangés sur un serveur et des outils propriétaires
  « pas compatibles avec Git » (rapport annuel, p. 7).
- **Une approbation lourde.** Chaque demande de deployment doit être
  approuvée par cinq personnes de plusieurs équipes : 24 h de plus en
  moyenne, parfois plus de 48 h (rapport annuel, p. 9). Selon DORA,
  l'approbation par des personnes extérieures à l'équipe pèse sur la
  performance de livraison, sans preuve d'un taux d'échec plus bas ;
  DORA recommande plutôt la revue par les pairs et des contrôles
  automatisés ([Streamlining change
  approval](https://dora.dev/capabilities/streamlining-change-approval/)).
- **Des rôles absents de l'organigramme.** Le Product Owner de S01 n'y
  figure pas, ni l'« équipe QA » citée en S07 (sans doute l'Integration
  Team). Aucun rôle n'est prévu pour la sécurité, le monitoring ou
  l'on-call. Les deux services Python (GSF-BACK-002, moteur de
  traduction, et GSL-BACK-002) n'ont pas de développeurs attitrés : les
  développeurs backend sont décrits en Java et en Node.js (schéma,
  p. 2-3 ; cartographie, p. 3).

**Risques.**

- **Dépendance à une personne.** Mathieu est le seul expert Ops et
  Ahmed le seul expert Dev : une absence ou un départ ralentirait
  fortement la release ou la résolution des incidents.
- **Cadence bloquée.** Tant que deployment et integration tests passent
  par deux personnes, livrer plus souvent est impossible, et leur
  absence arrête la chaîne.
- **Incidents sans responsable.** Si le moteur de traduction tombe en
  panne, aucun développeur n'est désigné pour le réparer.
- **Erreurs des débutants.** Six personnes sur dix-neuf sont débutantes
  (organigramme, p. 2) ; avec des procédures manuelles et peu
  documentées, le risque d'erreur humaine augmente, ce que le rapport
  annuel relève déjà (p. 6).
- **Transition vers le cloud freinée** par le manque de compétences
  (rapport annuel, p. 6).
- **Résistance au changement** (hypothèse, non documentée) : les Ops
  peuvent craindre de perdre le contrôle de la production, et les Devs
  de recevoir des tâches d'exploitation qu'ils ne maîtrisent pas.

**À retenir sur l'organisation.** Les équipes sont déjà découpées par
produit et ont un responsable commun, mais Dev et Ops travaillent en
silos : passages de relais manuels, outils différents, approbation par
cinq personnes. Le rythme dépend de quelques personnes (l'Integration
Team, deux experts), et des rôles manquent (Product Owner, sécurité,
on-call, services Python). Les compétences DevOps et cloud sont le
premier frein cité par la direction elle-même.

### 2.3 Stack technologique

**Outils par processus.** Le tableau range les outils cités dans les
documents selon les neuf étapes du cycle DevOps décrites par GitLab
([The DevOps lifecycle](https://about.gitlab.com/topics/devops/)) : plan,
create, verify, package, secure, release, configure, monitor, govern. Ce
découpage a été préféré aux quatre phases de Microsoft (planning,
development, delivery, operations), trop larges pour situer chaque
outil, et il correspond à l'outil de gestion du code déjà en place chez
GlossaPro. Les processus d'exploitation qu'il ne couvre pas (backup,
gestion des incidents) sont ajoutés à la fin.

| Étape du cycle | Étapes S01-S11 | Outil cité | Automatisé | Constat | Source |
|---|---|---|---|---|---|
| Plan | S01 | Jira | Non | Ticket avec spécifications, critères d'acceptation et priorités | Schéma organisationnel, p. 5 |
| Create | S02 | GitLab (Git) | Non (travail humain) | Code, commits et pushes dans le dépôt Git | Schéma, p. 5 ; cartographie, p. 3 |
| Verify | S05, S09 | Jenkins (S05) ; aucun pour S09 | S05 oui ; S09 non | Unit tests automatiques ; integration tests manuels, alors que la cartographie les dit automatiques | Schéma, p. 6-7 ; cartographie, p. 3 |
| Package | S04, S06 | Jenkins, Artifactory | Oui | Build et publication des artifacts ; synchronisation GitLab-Jenkins « souvent défaillante » | Schéma, p. 6 ; rapport annuel, p. 9 |
| Secure | — | Aucun | Non | Tests de sécurité manuels ; 15 failles critiques à la dernière analyse | Rapport annuel, p. 4 |
| Release | S03, S07, S08, S10, S11 | Aucun outil dédié ; e-mail pour S07 et S10 | Non | Tags, changelog et guides d'installation faits à la main (S03) ; notifications « par e-mail ou via un autre canal » ; deployment (S08) et release (S11) manuels | Schéma, p. 5, 7 et 8 |
| Configure | — | Ansible ; outils propriétaires des Ops | En partie | Ansible n'est relié qu'à Artifactory ; les Ops utilisent des outils de configuration qui « ne sont pas compatibles avec Git » et rangent leurs scripts sur un serveur | Cartographie, p. 3-4 ; rapport annuel, p. 7 |
| Monitor | — | Outil non nommé | — | Système « limité », indicateurs « dispersés », aucun dashboard centralisé ; incidents détectés après une heure | Rapport annuel, p. 4 et 8 |
| Govern | Avant S11 | Aucun | Non | Validations manuelles et approbation par 5 personnes, sans outil ni traçabilité décrits | Rapport annuel, p. 9 |
| Backup | — | Aucun | — | Aucun document ne décrit de backup, malgré des pertes de données | Rapport annuel, p. 4-5 |
| Gestion des incidents | — | Aucun | — | Aucun outil ni processus décrit ; résolution en 4 h en moyenne | Rapport annuel, p. 8 |

**À retenir sur les outils.** Les briques de base existent (Jira, GitLab,
Jenkins, Artifactory, Ansible), mais elles ne couvrent que le milieu de
la chaîne (create, verify en partie, package). Les étapes secure,
release, govern, backup et gestion des incidents n'ont aucun outil, et la
configuration est éclatée entre Ansible, des outils propriétaires et des
scripts non versionnés. Le rapport annuel signale lui-même la
« multiplicité des outils » et leurs « problèmes d'intégration »
(page 9) : la cible devra réduire le nombre d'outils plutôt que
l'augmenter, en partant de ceux déjà en place.

**Versions et cycle de vie.** Aucun document de GlossaPro ne donne la
version des logiciels utilisés : impossible de savoir s'ils sont encore
maintenus ni s'ils ont des failles connues. Le tableau indique donc, pour
chaque composant, la dernière version publiée, la version à viser et la
date de fin de support de cette version. Les recommandations sont des
cibles, à confirmer par un inventaire des versions réelles.

| Composant | Machine | Version chez GlossaPro | Dernière version | Version recommandée | Fin de support | Licence |
|---|---|---|---|---|---|---|
| Java (JDK) | GSL-BACK-001 | Non documentée | 27.0.1 (non LTS : 6 mois de support) | 25 LTS (Eclipse Temurin) | 30/09/2033 | GPL v2 avec exception (OpenJDK) ; Temurin gratuit |
| Spring Boot | GSL-BACK-001 | Non documentée | 4.2.0 | 4.2 (Java 17 à 27) | 31/12/2027 (support gratuit) | Apache 2.0 |
| Angular | GSL-FRONT-001 | Non documentée | 22.3.3 | 22 | 30/06/2028 | MIT |
| Node.js | GSF-BACK-001 | Non documentée | 26.15.0 | 26 LTS | 30/04/2029 | MIT |
| React | GSF-FRONT-001 | Non documentée | 19.3.1 | 19 | Aucune date publiée ; failles corrigées sur toutes les versions majeures touchées | MIT |
| Python | GSF-BACK-002, GSL-BACK-002 | Non documentée | 3.15.3 | 3.14 (la plus récente acceptée par TensorFlow) | 31/10/2030 | PSF |
| TensorFlow | GSF-BACK-002 | Non documentée | 2.22.0 (30/11/2026) | 2.22 | Aucune date trouvée | Apache 2.0 |
| Flask | GSL-BACK-002 | Non documentée | 3.1.3 | 3.1 | Seule la dernière version reçoit des correctifs | BSD 3 |
| PostgreSQL | GSF-DB-001 | Non documentée | 19.0 (19/11/2026) | 18, puis 19 après ses premières versions correctives | 14/11/2030 (18) | PostgreSQL (open source) |
| MongoDB | GSL-DB-001 | Non documentée | 9.0.9 | 9.0 | 31/10/2031 | SSPL (édition Community) |
| Redis | GSL-RED-001 | Non documentée | 8.12.2 | 8.12 | Aucune date publiée | Depuis Redis 8 : au choix RSALv2, SSPLv1 ou AGPLv3 ; BSD jusqu'à la 7.2 |
| GitLab | INT-GIT | Non documentée (édition inconnue) | 19.6.3 | 19.6, à mettre à jour chaque mois | 18/02/2027 | MIT (Community Edition) ; propriétaire pour les fonctions de l'Enterprise Edition |
| Jenkins | INT-JEN | Non documentée | 2.594 (hebdomadaire) | 2.580 LTS | Jusqu'à la ligne LTS suivante | MIT |
| Artifactory | INT-ART | Non documentée (édition inconnue) | 7.173.18 | 7.173 | 26/04/2028 | Propriétaire ; l'édition gratuite (OSS) ne gère que Maven, Gradle, Ivy, SBT et Generic |
| Ansible | INT-ANS | Non documentée | ansible-core 2.22.1 | ansible-core 2.22 | 31/05/2028 | GPL v3 |
| API gateway | WFR-001 | Produit non nommé | — | — | — | — |

Sources, consultées le 12/12/2026 : [endoflife.date](https://endoflife.date/)
pour les dates de fin de support et les dernières versions ; PyPI pour
[TensorFlow](https://pypi.org/project/tensorflow/) (versions de Python
acceptées) et [Flask](https://pypi.org/project/Flask/) ;
[politique de versions de Pallets](https://palletsprojects.com/versions)
(Flask) ; [politique de versions de
React](https://react.dev/community/versioning-policy) ; [prérequis de
Spring Boot](https://docs.spring.io/spring-boot/system-requirements.html) ;
[matrice des éditions de
JFrog](https://docs.jfrog.com/installation/docs/feature-comparison-matrix-for-self-mangaged-jpds) ;
fichiers de licence des dépôts officiels.

Ces dates montrent le rythme à suivre. GitLab sort une version par mois,
et ne corrige que les trois dernières ; Angular publie une version majeure
tous les six mois ; le support gratuit d'une version de Spring Boot dure
environ treize mois. Plusieurs versions récentes ne sont déjà plus
maintenues : Angular 20 depuis le 28/11/2026, Spring Boot 3.5 en support
gratuit depuis le 30/06/2026 ; Spring Boot 4.0 le sera le 31/12/2026 et
Node.js 22 le 30/04/2027. Les composants dépendent aussi les uns des
autres : TensorFlow 2.22 n'accepte pas encore Python 3.15, et Spring
Boot 4.2 demande au moins Java 17.

**Forces.**

- Tous les composants sont encore maintenus par leurs éditeurs : aucun
  n'est à abandonner pour cette raison.
- Chaque application sépare l'interface, les services et les données,
  et GlossaLearn dispose déjà d'un cache (Redis).
- La plupart des licences sont open source et permissives (MIT,
  Apache 2.0, BSD, PostgreSQL) : pas de coût de licence pour ces briques.

**Points faibles.**

- Aucune version n'est documentée : ni les fins de support ni les failles
  connues ne peuvent être vérifiées, alors que la dernière analyse a
  trouvé 15 failles critiques (rapport annuel, p. 4).
- La stack est hétérogène : trois langages (Java, JavaScript ou
  TypeScript, Python), deux frameworks frontend et deux moteurs de base de
  données pour onze développeurs. Chaque technologie demande sa propre
  chaîne de build, de tests et de mises à jour.
- Les mises à jour sont manuelles (section 2.1), alors que les rythmes de
  publication sont rapides : elles ne peuvent pas suivre.
- Deux licences sont plus restrictives que les autres : SSPL pour
  MongoDB ; RSALv2, SSPLv1 ou AGPLv3 pour Redis 8. Leurs conditions sont à
  faire vérifier, et des alternatives seront comparées en section 4.
- Les éditions de GitLab et d'Artifactory ne sont pas connues. Comme
  l'édition gratuite d'Artifactory ne gère ni les paquets npm ni les
  paquets Python, une édition payante est probable (hypothèse).

**Risques.**

- Une version sans support ne reçoit plus de correctifs de sécurité :
  ses failles restent ouvertes.
- Une montée de version faite dans l'urgence, quand le support s'arrête,
  peut casser l'application (incompatibilités entre composants).
- Le coût des licences payantes (GitLab, Artifactory) est inconnu et peut
  peser sur les choix de l'étape 2.

**À retenir sur la stack.** Les technologies sont actuelles et toutes
maintenues ; le problème n'est pas le choix des briques, mais l'absence
d'inventaire des versions et de mises à jour automatisées. La première
action sera un inventaire des composants et de leurs versions (SBOM,
Software Bill of Materials). Le remplacement éventuel d'un outil, pour
une raison de licence, de coût ou d'intégration, est comparé à ses
alternatives en section 4.

### 2.4 Pratiques de sécurité et de gestion des données

Les pratiques sont comparées à trois références : le RGPD, pour les
données personnelles ; le guide d'hygiène informatique de l'ANSSI
(42 mesures), pour la sécurité du système d'information ; le Top 10 des
risques CI/CD de l'OWASP, pour la chaîne de livraison. Quand une
information manque, une hypothèse est indiquée, à valider avec le
responsable infrastructure.

| Domaine | Constat chez GlossaPro | Source | Ce que demande la référence |
|---|---|---|---|
| Tests de sécurité | Manuels ; 15 failles critiques à la dernière analyse, dont 5 à corriger en urgence « pour éviter toute compromission des données des utilisateurs » | Rapport annuel, p. 4 | RGPD, art. 32 : tester « régulièrement » l'efficacité des mesures ; ANSSI, mesure 38 : contrôles et audits réguliers ; ANSSI, guide start-up, fiche 6 : analyse statique du code (SAST), gestion des composants tiers (SCA/SBOM) et des secrets dans la chaîne d'intégration ; ANSSI, fiche DevSecOps : contrôles de sécurité automatiques dans la CI/CD (analyses statique et dynamique, conformité de l'IaC) |
| Mises à jour | Versions non documentées ; mises à jour manuelles (section 2.3) | Cartographie, p. 3 | ANSSI, mesures 34 et 35 : inventaire, suivi des mises à jour et des fins de support |
| Secrets (mots de passe, tokens, clés) | Aucun document ne dit où ils sont rangés ; les scripts des Ops sont stockés sur un serveur, hors de Git ; hypothèse : des secrets s'y trouvent en clair | Rapport annuel, p. 7 | OWASP, CICD-SEC-6 : détecter les secrets dans le code, les limiter à chaque pipeline, les renouveler ; ANSSI : pas de mot de passe « en dur » ; fiche DevSecOps : un gestionnaire de secrets par environnement et des scans continus du code et des logs |
| Backup et restore | Aucun backup décrit ; restore en 4 h avec 3 % des transactions des dernières 24 h perdues ; perte de données lors d'une panne de 2 h | Rapport annuel, p. 4-5 | RGPD, art. 32 : pouvoir rétablir les données « dans des délais appropriés » ; ANSSI, mesure 37 : politique de sauvegarde et tests de restauration ; fiche « IT backup » : tests de restauration réguliers et backups hors ligne |
| Logs et détection | Monitoring « limité » ; une attaque par déni de service (DDoS) détectée après une heure ; indicateurs dispersés | Rapport annuel, p. 4 et 8 | ANSSI, mesure 36 : journaliser les événements critiques et les garder au moins un an ; RGPD, art. 33 : prévenir la CNIL dans les 72 h |
| Données personnelles | Le rapport annuel les cite, sans dire lesquelles ; délégué à la protection des données (DPO), registre des traitements et durées de conservation non documentés | Rapport annuel, p. 4 | RGPD, art. 25 : protection dès la conception, et pendant le traitement |
| Chiffrement | Aucune information, ni sur les échanges réseau ni sur les données stockées | — | RGPD, art. 32 : chiffrement ; ANSSI (2023) : intégrer la menace quantique à l'analyse de risque ; feuille de route européenne sur la cryptographie post-quantique |

Sources : [RGPD sur le site de la
CNIL](https://www.cnil.fr/fr/reglement-europeen-protection-donnees)
(articles 4, 25, 32, 33 et 83) ; [ANSSI, Guide d'hygiène
informatique](https://cyber.gouv.fr/publications/guide-dhygiene-informatique),
version 2.0 de septembre 2017, lue dans une copie archivée du site
(mesures 34 à 38) ; ANSSI, Guide de cybersécurité à l'usage des
start-up du numérique, février 2026 (fiche 6, p. 18-19) ; ANSSI,
fiches « Back to basics » DevSecOps (v1.0, février 2024) et IT backup
(v1.1, décembre 2023) ; ANSSI, position sur la transition vers la
cryptographie post-quantique (mise à jour du 21/12/2023) ; [OWASP, CICD-SEC-6 Insufficient Credential
Hygiene](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-06-Insufficient-Credential-Hygiene) ;
[feuille de route européenne pour la cryptographie
post-quantique](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography),
version 1.1 du 11/06/2025 (p. 2, 7 et 8). Consultées les 12, 13 et
14/12/2026.

**Menace post-quantique.** Des données chiffrées aujourd'hui peuvent être
copiées puis déchiffrées plus tard, quand un ordinateur quantique en sera
capable (« store now, decrypt later »). L'ANSSI demande d'intégrer
cette menace à l'analyse de risque et recommande des solutions hybrides
(algorithme classique et algorithme post-quantique combinés) pour les
données à protéger au-delà de 2030. La feuille de route européenne
classe en risque élevé les données qui doivent rester confidentielles
dix ans ou plus, et vise leur protection d'ici fin 2030. Aucune
information n'indique la durée de confidentialité des textes confiés à
GlossaFlow : le niveau de risque reste à établir.

**Forces.**

- La direction place la sécurité parmi ses priorités et prévoit des
  outils de monitoring en temps réel (rapport annuel, p. 4 et 10).
- Une analyse de sécurité a été faite : les failles sont connues et
  comptées, ce qui permet de les traiter par priorité.
- Chaque application a sa propre base de données (cartographie, p. 3) :
  une faille sur l'une n'expose pas directement les données de l'autre.

**Points faibles.**

- La sécurité n'est vérifiée qu'en fin de chaîne, à la main, et ne suit
  donc pas le rythme des changements.
- Aucun backup ni test de restauration n'est décrit, alors que des
  données ont déjà été perdues.
- Rien n'est documenté sur les secrets, les droits d'accès, le
  chiffrement ou les données personnelles traitées.
- La détection est lente : une heure pour repérer une attaque, sans logs
  centralisés.

**Risques.**

- **Fuite de données personnelles** par l'une des cinq failles urgentes :
  préjudice pour les utilisateurs, notification à la CNIL, amende pouvant
  atteindre 10 M€ ou 2 % du chiffre d'affaires mondial (RGPD, art. 83).
- **Nouvelle perte de données** sans backup testé : le restore reste
  incertain et lent.
- **Fuite de secrets** à partir des scripts hors de Git (hypothèse) : un
  token d'accès à la production permettrait de modifier le SI.
- **Notification hors délai** à la CNIL, faute de détection et de
  processus d'incident.
- **Confidentialité à long terme** des textes des clients, si leur durée
  de confidentialité dépasse dix ans (menace post-quantique).

**À retenir sur la sécurité et les données.** La sécurité est contrôlée
tard et à la main, et la protection des données repose sur peu de
mesures décrites : ni backup, ni gestion des secrets, ni chiffrement
documentés. Les références (RGPD, ANSSI, OWASP) convergent vers les
mêmes actions : contrôles automatiques dans le pipeline (shift-left),
secrets retirés du code, backup testé, logs centralisés, inventaire
des composants.

### 2.5 Cartographie du SI et dépendances entre composants

**Méthode.** Le schéma ci-dessous redessine la cartographie fournie par
GlossaPro (cartographie du SI, pages 2 à 6) en suivant l'approche du
[modèle C4](https://c4model.com/) de Simon Brown : il montre les blocs
qui composent les applications (interfaces, services, bases de données),
leurs échanges, et les machines sur lesquelles ils tournent. Le modèle C4
sépare d'ordinaire ces deux vues ; elles sont réunies ici, car chaque
bloc de GlossaPro a sa propre VM (virtual machine). Les problèmes sont
repérés par des couleurs et par du texte. Le même schéma servira de base
pour représenter l'état visé.

```mermaid
flowchart TB
  %% GlossaLearn est déclaré avant GlossaFlow pour que GlossaFlow
  %% s'affiche à gauche.
  USERS(["Utilisateurs"])
  subgraph PROD["Production · 10 VM"]
    WFR["WFR-001 · couche web<br/>API gateway<br/>single point of failure"]
    subgraph GSL["GlossaLearn · apprentissage"]
      GSLF["GSL-FRONT-001<br/>interface · Angular"]
      GSLB1["GSL-BACK-001<br/>service principal<br/>Java · Spring Boot"]
      GSLB2["GSL-BACK-002<br/>service des exercices<br/>Python · Flask"]
      GSLDB[("GSL-DB-001<br/>MongoDB")]
      GSLR[("GSL-RED-001<br/>cache Redis")]
    end
    subgraph GSF["GlossaFlow · traduction"]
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
    INTEG["integration environment"]
    SUP["monitoring"]
    SAV["backup"]
  end
  USERS --> WFR
  WFR --> GSLF
  WFR --> GSFF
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
  ART -. "deployment manuel S08" .-> INTEG
  ART -. "release manuelle S11" .-> PROD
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
| Cadre rouge épais | Single point of failure (SPOF) |
| Fond jaune, cadre orange | Rôle incohérent ou non documenté (voir les points faibles) |
| Cadre gris en pointillés | Élément absent de l'inventaire |
| Flèche en pointillés | Deployment (S08) ou release (S11) manuels, section 2.1 |
| Flèche pleine | Échange de données ou d'artifacts |

**Description du schéma.** Tous les utilisateurs passent par
l'API gateway WFR-001, seule porte d'entrée de la couche web, qui
oriente le trafic vers GlossaFlow ou GlossaLearn. Dans GlossaFlow,
l'interface React (GSF-FRONT-001) appelle le service principal Node.js
(GSF-BACK-001) par une API REST ; celui-ci confie la traduction au moteur
Python et TensorFlow (GSF-BACK-002) par une API interne, et les deux
services interrogent la base PostgreSQL (GSF-DB-001). Dans GlossaLearn,
l'interface Angular (GSL-FRONT-001) appelle le service principal Java
Spring Boot (GSL-BACK-001), qui obtient les exercices auprès du service
Python et Flask (GSL-BACK-002) ; les deux services interrogent la base
MongoDB (GSL-DB-001), et le service des exercices envoie des
notifications vers le cache Redis (GSL-RED-001). Côté outils, GitLab
déclenche les pipelines de Jenkins, qui range et récupère les artifacts
dans Artifactory ; Ansible n'est relié qu'à Artifactory. Les artifacts
sont installés à la main dans l'integration environment (S08), absent
de l'inventaire, puis en production (S11). Aucun outil de monitoring ni
de backup n'est inventorié.

**Inventaire.** Ressources par zone, d'après la cartographie (pages 4
et 5) :

| Zone | Machines | Processeurs virtuels | Mémoire | Disque SSD |
|---|---|---|---|---|
| Outils DevOps (INT-GIT, INT-JEN, INT-ART, INT-ANS) | 4 | 14 | 44 Go | 370 Go |
| Couche web (WFR-001) | 1 | 2 | 8 Go | 30 Go |
| GlossaFlow (GSF-FRONT-001 à GSF-DB-001) | 4 | 14 | 72 Go | 750 Go |
| GlossaLearn (GSL-FRONT-001 à GSL-RED-001) | 5 | 16 | 80 Go | 800 Go |
| **Total** | **14** | **46** | **204 Go** | **1 950 Go** |

Le rapport annuel indique une infrastructure « composée de seulement
4 serveurs physiques » (page 4). Hypothèse retenue : les 14 machines de
l'inventaire sont des VM réparties sur ces 4 serveurs ;
leur répartition n'est pas documentée.

**Dépendances entre composants.** D'après les flux décrits
(cartographie, page 6) et le schéma de la cartographie (page 4) :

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

**Forces.**

- Les couches et les applications sont bien séparées : chaque
  application a ses propres services et sa propre base de données ; seule
  l'API gateway est commune (cartographie, page 3).
- L'inventaire est précis et le nommage régulier (zone ou application,
  rôle, numéro, par exemple GSF-BACK-002) : c'est une bonne base pour
  décrire l'infrastructure sous forme de code.
- Les outils de base d'une chaîne DevOps sont déjà en place : gestion du
  code (GitLab), CI (Jenkins), stockage des artifacts
  (Artifactory) et configuration automatisée (Ansible).

**Points faibles.**

- Aucune redondance dans l'inventaire : chaque composant n'existe qu'en
  un exemplaire, et l'API gateway WFR-001 est un single point of
  failure (SPOF) commun aux deux applications. Le rapport annuel le
  reconnaît : « la majorité des composants critiques de notre SI ne sont
  pas redondants » (page 4) ; il relie aussi les lenteurs de GlossaLearn
  à ce « manque de redondance » (page 3).
- Aucun lien automatisé entre les outils DevOps et les serveurs : le
  deployment (S08) et la release (S11) sont manuels (section 2.1).
- Des éléments manquent à l'inventaire : l'integration environment,
  où ont lieu S08 et S09 (la cartographie cite un environnement de
  « staging », page 3, sans doute le même, mais aucune machine ne lui
  correspond) ; le monitoring, dont le rapport annuel confirme
  l'« absence de tableau de bord centralisé » (page 8) ; le backup,
  qu'aucun document ne décrit.
- La documentation est incohérente ou incomplète : Redis, présenté comme
  un cache, n'est relié qu'au service des exercices, pour des
  notifications ; Ansible, censé automatiser « la configuration des
  serveurs et des environnements » (cartographie, page 3), n'est relié
  qu'à Artifactory sur le schéma (page 4) ; la cartographie annonce une
  « exécution automatique » des integration tests, alors que le schéma
  organisationnel les montre manuels (S09) ; aucune version de logiciel
  n'est indiquée.

**Risques.**

- Panne de l'API gateway ou d'un serveur physique : plusieurs services,
  voire les deux applications, s'arrêtent en même temps. Une défaillance
  de serveur a déjà causé 90 minutes d'interruption (rapport annuel,
  page 8).
- Perte de données : elle s'est déjà produite. Après un incident
  matériel, la récupération des données a pris 4 heures et 3 % des
  transactions des dernières 24 heures ont été perdues (rapport annuel,
  page 5) ; une panne de 2 heures a aussi causé une « perte de données
  importante » (page 4). Or aucun document ne décrit de backup : ni
  ce qu'il couvre, ni à quelle fréquence, ni où, ni si un restore a
  déjà été testé. Le rapport annuel demande lui-même des
  « mécanismes de récupération automatisés » (page 5).
- Pics de charge de GlossaLearn : un seul exemplaire de chaque service et
  « absence de mécanisme de scalabilité automatique » (rapport annuel,
  page 4). Le temps de réponse atteint 30 secondes pour 5 visées, et la
  disponibilité est tombée à 85 % pour 99,5 % visés lors d'une campagne
  promotionnelle, ce qui a coûté 5 % des abonnements du trimestre
  (page 3).
- Failles non suivies : sans les versions des logiciels, impossible de
  savoir si un composant est en fin de support ou touché par une faille
  connue (CVE, *Common Vulnerabilities and Exposures*).

**À retenir.** Le SI de GlossaPro est bien découpé, mais aucun composant
n'est doublé dans l'inventaire : l'API gateway WFR-001, ou la panne de
l'un des 4 serveurs physiques, peut arrêter plusieurs services d'un coup,
et des données ont déjà été perdues. Les outils DevOps ne sont pas reliés
aux serveurs, ce qui confirme le deployment et la release manuels de la
section 2.1. Enfin, la carte elle-même est incomplète : ni integration
environment, ni monitoring, ni backup, ni versions.

**État visé.** Le schéma suivant reprend la même représentation pour
montrer le SI à la fin du jalon J3 de la proposition de processus DevOps.
Les choix d'outils sont justifiés en section 4 ; l'architecture est
détaillée dans le document technique (section 2.4).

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
    MON["INT-MON · métriques et logs<br/>Prometheus<br/>Grafana · Loki"]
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
  GIT -- "jobs" --> RUN
  RUN --> SON
  GIT -- "jobs et paquets" --> ANS
  ANS -- "deployment automatique" --> STGA
  ANS -- "release déclenchée<br/>par une personne" --> PROD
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
l'inventaire actuel. Fond blanc : élément existant ; « 001 et 002 »
signale un deuxième exemplaire à créer.

| Constat actuel | État visé |
|---|---|
| API gateway et services en un seul exemplaire | Deux exemplaires, sur des serveurs physiques différents, si leur capacité le permet |
| Outils DevOps sans lien automatisé avec les serveurs | Ansible installe les applications, lancé par le pipeline |
| Jenkins et Artifactory séparés de GitLab | GitLab porte le code, les pipelines et les paquets |
| Integration environment absent de l'inventaire | Environnement inventorié, configuré comme la production |
| Ni monitoring ni backup inventoriés | Serveur de monitoring et serveur de backup, avec une copie hors ligne |

## 3. Analyse des besoins et des problématiques

<!-- Consigne du modèle : besoins fonctionnels et techniques priorisés ;
problématiques de productivité et de performance ; contraintes
transverses : accessibilité numérique (RGAA), inclusion des personnes en
situation de handicap (PSH), impact écologique ; indicateurs pertinents
pour évaluer la performance des processus actuels. La page Livrables
demande aussi des recommandations pour l'inclusion des PSH. -->

Les besoins ci-dessous découlent des constats de la section 2 et des
points de friction F1 à F10 (section 2.1). Ils sont écrits du point de
vue de ceux qui les expriment ; les solutions sont comparées en
section 4.

### 3.1 Besoins des équipes Dev et Ops, priorisés

Un besoin **fonctionnel** décrit ce que les équipes ou les clients
doivent pouvoir faire (« livrer une correction dans la journée ») ; un
besoin **technique** décrit une capacité du système qui le rend possible
(« un pipeline sans étape manuelle »).

Les priorités suivent la méthode MoSCoW du DSDM Agile Project Framework.
Un besoin est *Must have* si, sans lui, la transformation n'a plus de
sens ; s'il existe un contournement, même manuel et pénible, il est
*Should have* ou *Could have* ; *Won't have this time* signale ce qui
est volontairement laissé hors de cette première étape. Le DSDM
recommande de ne pas consacrer plus d'environ 60 % de l'effort aux
*Must have* : l'effort de chaque besoin sera estimé à l'étape de
conception, et cette règle vérifiée à ce moment-là.

| N° | Besoin | Exprimé par | Type | Constat d'origine | Priorité |
|---|---|---|---|---|---|
| B1 | Livrer du commit à la production sans transmission manuelle entre équipes | Dev et Ops | Fonctionnel | F1, F2, F3 ; 70 % des tâches de deployment manuelles ; deployment en 8 h pour 2 h visées (rapport annuel, p. 3 et 6) | Must |
| B2 | Détecter les défauts avant la production, par des tests automatisés à chaque changement | Dev | Technique | F4, F10 ; 40 % de tests automatisés pour 80 % visés ; 10 bugs critiques découverts en production (p. 6) | Must |
| B3 | Détecter automatiquement les failles, les composants obsolètes et les secrets publiés, à chaque changement | Dev et Ops | Technique | 15 failles critiques, dont 5 urgentes, trouvées par des tests manuels (p. 4) ; versions non documentées (sections 2.3 et 2.4) | Must |
| B4 | Restaurer les données rapidement et sans perte, avec des backups automatisés et des restores testés | Ops et direction | Fonctionnel | F8 ; restore en 4 h et 3 % des transactions des dernières 24 h perdues (p. 4-5) ; aucun backup décrit (section 2.4) | Must |
| B5 | Voir l'état de tout le SI en un seul endroit et être alerté avant les utilisateurs | Ops | Fonctionnel | F7 ; attaque et panne serveur détectées après une heure ; indicateurs dispersés (p. 4 et 8) | Must |
| B6 | Partager un même dépôt Git pour le code, les scripts et la configuration de l'infrastructure | Ops | Technique | Scripts des Ops sur un serveur, hors de Git ; outils de configuration propriétaires incompatibles avec Git (p. 7) | Should |
| B7 | Remplacer les cinq approbations manuelles par des contrôles automatiques et une revue proportionnée au risque | Dev et Ops | Fonctionnel | F5 ; 24 h ajoutées en moyenne, plus de 48 h en période chargée (p. 9) | Should |
| B8 | Absorber les pics de charge sans dégrader le service | Direction et clients | Fonctionnel | GlossaLearn : 30 s de réponse pour 5 s visées, 85 % de disponibilité pour 99,5 % visés, 5 % des abonnements perdus ; 4 serveurs physiques sans redondance ni scalabilité automatique (p. 3-4) | Should |
| B9 | Disposer d'un chemin de hotfix court et tracé | Dev et Ops | Fonctionnel | F9 ; chemin non documenté (section 2.1) | Should |
| B10 | Des outils de la chaîne bien intégrés, sans synchronisation fragile | Dev et Ops | Technique | F6 ; 15 % des builds en erreur ; résolution des incidents allongée de 30 % (p. 9) | Should |
| B11 | Monter en compétences sur les tests automatisés, le cloud et l'IaC | Dev et Ops | Fonctionnel | 60 % des équipes ne maîtrisent pas pleinement le cloud (p. 6) ; 6 débutants (section 2.2) | Should |
| B12 | Rendre GlossaLearn et GlossaFlow accessibles aux personnes en situation de handicap, et le vérifier à chaque livraison | Clients et direction | Fonctionnel | Aucune information sur l'accessibilité actuelle ; obligation légale (section 3.4) | Should |
| B13 | Réduire l'empreinte environnementale de l'infrastructure et de la CI | Direction | Technique | Aucune mesure de consommation documentée (section 3.4) | Could |
| B14 | Préparer la cryptographie post-quantique (inventaire des algorithmes, agilité cryptographique) | Ops et direction | Technique | Section 2.4 | Could |

**Won't have this time.** Trois sujets sont volontairement laissés hors
de cette première étape :

- la migration complète vers un cloud public : 60 % des équipes ne
  maîtrisent pas encore le cloud (rapport annuel, p. 6), et le besoin
  B8 peut d'abord être traité par la redondance et la scalabilité ;
- la réécriture du code des applications pour accélérer la traduction
  (15 minutes par document pour 5 visées, p. 3) : c'est un chantier de
  développement ; la transformation DevOps apporte la mesure (B5) qui
  permettra de trouver la cause ;
- le niveau *elite* de DORA dès la première année : le rapport DORA
  2024 conseille de viser l'amélioration, pas forcément ce niveau
  (p. 14).

**Pourquoi B4 et B5 sont *Must have*.** Sans eux, aucun contournement :
des données ont déjà été perdues, et une panne n'est connue qu'une heure
après. B6 à B12 ont un contournement manuel, coûteux mais possible.

**B12 est *Should have*, mais sous contrainte légale.** Un audit manuel
peut remplacer le contrôle automatique pendant un temps ; l'obligation
légale, elle, s'applique déjà (section 3.4).

### 3.2 Problématiques de productivité et de performance

Chaque problématique est formulée comme une question à laquelle la
conception (document technique et proposition de processus DevOps) devra
répondre.

| N° | Problématique | Constats chiffrés | Besoins liés |
|---|---|---|---|
| P1 | Comment livrer plus vite et plus souvent, sans dépendre de transmissions manuelles entre équipes ? | Deployment en 8 h pour 2 h visées, 12 h au dernier deployment majeur (p. 3) ; lead time estimé à 34 h 30 en moyenne et flow efficiency de 22 % (section 2.1) ; 24 h d'approbation (p. 9) ; cycle de mise à jour allongé de 3 à 5 jours et coût des mises à jour + 20 % (p. 8) | B1, B6, B7, B10 |
| P2 | Comment trouver les défauts et les failles avant la production ? | 40 % de tests automatisés ; 10 bugs critiques après le dernier deployment et coûts de maintenance + 15 % (p. 6) ; 15 failles critiques (p. 4) ; 15 % des builds en erreur (p. 9) | B2, B3, B10 |
| P3 | Comment tenir les performances promises aux clients, surtout pendant les pics ? | GlossaFlow : 15 min par document pour 5 visées, réclamations + 25 % (p. 3) ; GlossaLearn : 30 s de réponse pour 5 visées, 85 % de disponibilité pour 99,5 % visés (p. 3) | B5, B8 |
| P4 | Comment détecter un incident en quelques minutes et rétablir le service en moins d'une heure ? | Détection après 1 h (p. 4 et 8) ; résolution en 4 h pour 1 h visée (p. 8) ; restore en 4 h avec 3 % des transactions perdues (p. 4-5) | B4, B5, B9 |
| P5 | Comment faire travailler Dev et Ops avec les mêmes outils et les mêmes compétences ? | Scripts hors de Git, outils propriétaires (p. 7) ; 60 % des équipes peu à l'aise avec le cloud (p. 6) ; Integration Team de 2 personnes qui porte 43 % du process time (section 2.1) | B6, B11 |

### 3.3 Indicateurs de performance

**Les 5 métriques DORA.** DORA (DevOps Research and Assessment, programme
de recherche de Google Cloud) mesure la performance de livraison par
cinq métriques : trois de débit (*throughput*) et deux d'instabilité.
Pour chacune, la valeur actuelle vient des documents fournis ; quand
elle n'est pas mesurée, la première cible est de l'établir pendant
quelques mois avant de fixer un objectif chiffré (valeur de référence).

| Métrique | Ce qu'elle mesure | Valeur actuelle | Première cible proposée |
|---|---|---|---|
| Deployment frequency | Nombre de deployments sur une période | Non documentée | Au moins un deployment par semaine (niveau *high* de DORA 2024) ; hypothèse à valider |
| Change lead time | Délai entre le commit et la production | Environ 34 h 30 en moyenne de S03 à la production, 61 h 30 ou plus au pire ; le délai entre le commit et S03 n'est pas documenté (section 2.1) | Moins d'un jour (niveau *elite*), une fois les attentes F5 réduites |
| Change fail rate | Part des deployments qui demandent une intervention immédiate (rollback ou hotfix) | Non mesurée ; 10 bugs critiques au dernier deployment (p. 6) | Établir la valeur de référence, puis la réduire |
| Failed deployment recovery time | Temps pour rétablir le service après un deployment raté | Non mesurée séparément ; tous incidents confondus : 4 h en moyenne (p. 8) | 1 h : l'objectif que GlossaPro s'est fixé (p. 8), qui correspond au niveau *elite* de DORA 2024 |
| Deployment rework rate | Part des deployments non prévus, faits à cause d'un incident en production | Non mesurée | Établir la valeur de référence (DORA ne publie pas encore de niveaux pour cette métrique) |

Les niveaux cités viennent du rapport DORA 2024 (p. 13) : *elite*,
moins d'un jour de lead time et moins d'une heure de recovery ; *high*,
entre un deployment par jour et un par semaine.

**Indicateurs propres à GlossaPro.** Les métriques DORA ne couvrent que
la livraison. Les indicateurs suivants viennent du rapport annuel, qui
fixe souvent lui-même la cible.

| Indicateur | Valeur actuelle | Cible | Source |
|---|---|---|---|
| Durée d'un deployment | 8 h en moyenne | 2 h | Rapport annuel, p. 3 et 6 |
| Part des tests automatisés | 40 % | 80 % | p. 6 |
| Part des tâches de deployment automatisées | 30 % (70 % manuelles) | Non fixée par le rapport | p. 6 |
| Délai d'approbation d'un deployment | 24 h en moyenne, plus de 48 h en période chargée | Non fixée par le rapport | p. 9 |
| Builds en erreur | 15 % au dernier deployment | Non fixée par le rapport | p. 9 |
| Délai de détection d'un incident | 1 h | Non fixée par le rapport ; hypothèse : quelques minutes grâce à une alerte automatique | p. 4 et 8 |
| Temps moyen de résolution des incidents | 4 h | 1 h | p. 8 |
| RTO (*Recovery Time Objective*) : durée d'interruption maximale acceptée | 4 h constatées lors d'un incident matériel | Hypothèse : 1 h, alignée sur l'objectif de résolution | p. 4-5 |
| RPO (*Recovery Point Objective*) : quantité de données qu'on accepte de perdre | 3 % des transactions des dernières 24 h perdues | Proposition : environ 1 minute pour PostgreSQL (section 4.4) ; à valider par la direction, d'après l'impact sur l'activité, comme la valeur pour MongoDB | p. 4-5 |

Le RTO et le RPO viennent du plan de continuité (NIST SP 800-34 Rev. 1) :
ils couvrent les pannes qui ne viennent pas d'un deployment, comme
l'incident matériel du rapport annuel, que les métriques DORA ne
mesurent pas.

**Objectifs de service (SLO).** Un SLI (*Service Level Indicator*) est une
mesure du service vu par l'utilisateur ; un SLO (*Service Level
Objective*) est la valeur visée pour cette mesure, sur une période
donnée. Le rapport annuel fixe déjà trois objectifs : ils deviennent les
SLO proposés, sur une période de 30 jours (hypothèse).

| Service | SLI | SLO proposé | Source de la cible |
|---|---|---|---|
| GlossaLearn | Part du temps où le service répond | 99,5 % sur 30 jours, soit au plus 3 h 36 d'indisponibilité | p. 3 |
| GlossaLearn | Temps de réponse | 5 s au plus, y compris pendant les pics | p. 3 |
| GlossaFlow | Temps de traitement d'un document | 5 min au plus | p. 3 |

La marge entre 100 % et le SLO (ici 3 h 36 par mois) s'appelle le budget
d'erreur : tant qu'il n'est pas consommé, les équipes peuvent livrer ;
s'il est dépassé, la fiabilité passe avant les nouvelles fonctionnalités.

### 3.4 Contraintes transverses : accessibilité, inclusion et écologie

**Accessibilité numérique et inclusion des personnes en situation de
handicap (PSH).**

- Le cadre : le RGAA (Référentiel général d'amélioration de
  l'accessibilité) est la grille française de contrôle ; la version de
  référence est la 4.1.2. La version 5 est annoncée pour fin 2026 :
  elle intègre les WCAG 2.2 et ajoute les applications mobiles et les
  documents bureautiques.
- L'obligation : depuis le 28/06/2025, la directive européenne sur
  l'accessibilité (*European Accessibility Act*, EAA), transposée dans le
  Code de la consommation, s'applique notamment au commerce
  électronique. Seules sont dispensées les entreprises de services de
  moins de 10 personnes dont le chiffre d'affaires ou le bilan ne dépasse
  pas 2 M€ : GlossaPro, avec 19 personnes dans ses seules équipes
  techniques, n'est pas dans ce cas.
- Ce qui concerne GlossaPro (hypothèses) : GlossaLearn vend des
  abonnements en ligne (le rapport annuel parle d'abonnements et de
  campagnes promotionnelles, p. 3) ; ses utilisateurs comprennent des
  élèves qui préparent des examens (p. 3), dont certains sont en
  situation de handicap. Le type de clients de GlossaFlow (entreprises
  ou particuliers) n'est pas documenté : il détermine si l'EAA
  s'applique aussi à ce produit.
- Le constat : aucun document ne décrit l'état d'accessibilité des deux
  applications (ni audit, ni déclaration d'accessibilité).

Recommandations pour l'inclusion des PSH :

1. Faire un premier audit RGAA de GlossaLearn, puis de GlossaFlow, pour
   connaître le point de départ.
2. Ajouter un contrôle d'accessibilité automatique au pipeline, pour
   bloquer les régressions à chaque livraison (outil comparé en
   section 4). Un outil automatique ne trouve pas tous les défauts
   (service public britannique GOV.UK) : l'audit manuel et les tests avec
   des technologies d'assistance, comme un lecteur d'écran, restent
   nécessaires.
3. Inscrire l'accessibilité dans les critères d'acceptation de chaque
   fonctionnalité, et former les développeurs front-end.
4. Publier une déclaration d'accessibilité pour chaque application et
   proposer un moyen de signaler un problème.
5. Rendre accessibles aussi les outils internes et les documents :
   dashboards, procédures d'on-call et livrables de ce projet (titres
   structurés, textes alternatifs, contrastes, tableaux avec en-têtes),
   pour inclure les collaborateurs en situation de handicap.

**Impact écologique.** Le RGESN (Référentiel général d'écoconception de
services numériques), publié le 17/05/2024 par l'Arcep et l'Arcom avec
l'ADEME, rassemble 78 critères. Aucun document de GlossaPro ne mesure la
consommation de l'infrastructure. Les critères retenus ici touchent
l'infrastructure et la CI, au cœur de ce projet :

- mesurer d'abord : consommation des serveurs et durée des pipelines ;
- dimensionner au plus juste, et réduire la capacité en dehors des pics
  plutôt que de garder des serveurs prévus pour le pic : la même
  scalabilité sert la performance (B8) et l'écologie ;
- arrêter les environnements de test en dehors des heures de travail ;
- limiter la durée de conservation des artifacts et des logs techniques,
  en gardant au moins un an les logs de sécurité que l'ANSSI demande
  (section 2.4) ;
- réutiliser le cache de la CI pour éviter de reconstruire ce qui n'a
  pas changé.

### Sources de la section 3

[DSDM Agile Project Framework Handbook, chapitre 10,
MoSCoW](https://www.agilebusiness.org/resource/what-is-moscow-prioritization/)
(Agile Business Consortium) ; [DORA, Software delivery performance
metrics](https://dora.dev/guides/dora-metrics/), mise à jour du
05/01/2026 ; [rapport DORA
2024](https://dora.dev/research/2024/dora-report/) (p. 13 et 14) ;
[Google, Site Reliability Engineering, chapitre Service Level
Objectives](https://sre.google/sre-book/service-level-objectives/) ;
NIST SP 800-34 Rev. 1, *Contingency Planning Guide for Federal
Information Systems* (2010) ; [RGAA
4.1.2](https://accessibilite.numerique.gouv.fr/) et [annonce du RGAA
5](https://design.numerique.gouv.fr/articles/2026-03-02-rgaa5/) ;
[DGCCRF, directive
« Accessibilité »](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/professionnels-vos-produits-et-services-doivent-etre-conformes-la-directive-accessibilite)
et article L412-13 du Code de la consommation ; [GOV.UK, Public sector
website and mobile application accessibility
monitoring](https://www.gov.uk/guidance/public-sector-website-and-mobile-application-accessibility-monitoring) ;
[Arcep, RGESN
2024](https://www.arcep.fr/actualites/actualites-et-communiques/detail/n/environnement-rgesn-170524.html).
Consultées le 14/12/2026.

**À retenir.** Cinq besoins sont indispensables : une livraison sans
transmission manuelle, des tests automatisés, des contrôles de sécurité
automatiques, des backups testés et un monitoring centralisé. La
réussite se mesure avec les 5 métriques DORA, complétées par les cibles
que GlossaPro s'est déjà fixées (deployment en 2 h, 80 % de tests
automatisés, incidents résolus en 1 h, 99,5 % de disponibilité).
L'accessibilité est une obligation légale pour la vente en ligne, et
l'écologie rejoint la performance : une infrastructure qui s'adapte à
la charge consomme moins hors des pics.

## 4. Analyse des solutions technologiques

<!-- Consigne du modèle : pour chaque comparaison : solutions étudiées et
critères de comparaison ; forces et limites de chaque option ; solution
retenue et justification au regard des contraintes du projet. -->

Chaque comparaison part d'un besoin de la section 3 et confronte
l'outil en place chez GlossaPro à des alternatives. Principe directeur :
partir de l'existant et ne changer d'outil que si un manque le justifie,
car le rapport annuel reproche déjà la « multiplicité des outils »
(p. 9).

### 4.1 Méthode et critères

Les options sont notées avec une matrice de décision pondérée (méthode
décrite par l'ASQ, *American Society for Quality*) : chaque option
reçoit une note de 1 (faible) à 5 (fort) par critère, la note est
multipliée par le poids du critère, puis les produits sont additionnés
(total sur 60). Comme le rappelle l'ASQ, le meilleur score n'est pas
forcément l'option à retenir : quand les scores sont proches, le choix
est tranché par le contexte, et il est justifié par écrit.

| Critère | Poids | Ce qui est évalué chez GlossaPro |
|---|---|---|
| Réponse au besoin | 3 | Couverture du besoin de la section 3 |
| Intégration avec l'existant | 3 | Lien avec GitLab, Ansible et les serveurs actuels ; moins d'outils à relier |
| Prise en main | 2 | Effort pour des équipes qui comptent 6 débutants, dont 60 % sont peu à l'aise avec le cloud |
| Coût et licence | 2 | Licence open source et maintenue de préférence ; coût d'hébergement ou d'édition payante |
| Sécurité et maintenance | 2 | Correctifs suivis, projet actif, historique d'incidents |

Avant toute note, un critère est éliminatoire : la confidentialité du
code et des données des clients. Une solution qui envoie le code ou les
données chez un tiers sans garantie (RGPD, section 2.4) n'est pas notée.

Les licences et l'activité des projets ont été vérifiées sur leurs dépôts
officiels le 14/12/2026 : tous ont reçu des modifications en
novembre ou décembre 2026, aucun n'est archivé.

### 4.2 Orchestrateur CI/CD (besoins B1 et B10)

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| Jenkins (en place, MIT) | 4 | 2 | 3 | 5 | 3 | 40 |
| GitLab CI (inclus dans GitLab) | 5 | 5 | 4 | 5 | 4 | **56** |
| GitHub Actions | 5 | 1 | 4 | 3 | 4 | 40 |

- **Jenkins.** Forces : connu des équipes, très riche en plugins, licence
  MIT. Limites : outil séparé de GitLab, dont la synchronisation est
  « souvent défaillante » (15 % des builds en erreur, rapport annuel,
  p. 9) ; chaque plugin est une dépendance de plus à mettre à jour.
- **GitLab CI.** Forces : déjà fourni par le GitLab de GlossaPro, y
  compris dans l'édition gratuite, avec les registries de paquets et de
  containers, l'analyse statique de base et la détection de secrets ;
  le pipeline est décrit dans un fichier versionné avec le code.
  Limites : migration des jobs Jenkins existants ; runners à installer
  et à maintenir.
- **GitHub Actions.** Forces : très répandu et bien documenté. Limites :
  le code de GlossaPro est sur GitLab ; l'adopter imposerait de migrer
  aussi le code, l'inverse du principe directeur. (Le pipeline de
  démonstration livré avec ce projet utilise GitHub Actions pour des
  raisons pratiques ; la recommandation pour GlossaPro reste GitLab CI.)

**Retenu : GitLab CI**, en remplacement progressif de Jenkins. Un outil
de moins supprime la synchronisation GitLab-Jenkins, première cause
d'erreurs de build citée par le rapport annuel.

### 4.3 Contrôles de sécurité dans le pipeline (besoins B2 et B3)

Trois familles de contrôles sont nécessaires (ANSSI, guide start-up,
fiche 6) : l'analyse statique du code (SAST), l'analyse des composants
et des images (SCA), et la détection des secrets.

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| **SAST** — SonarQube Community Build (LGPL-3.0) | 5 | 4 | 4 | 4 | 4 | **51** |
| SAST — Semgrep Community Edition (LGPL-2.1) | 3 | 4 | 3 | 5 | 4 | 45 |
| **SCA** — Trivy (Apache-2.0) | 5 | 4 | 4 | 5 | 3 | **51** |
| SCA — Grype (Apache-2.0) | 3 | 4 | 4 | 5 | 4 | 47 |
| **Secrets** — gitleaks (MIT) | 4 | 4 | 5 | 5 | 4 | **52** |
| Secrets — TruffleHog (AGPL-3.0) | 5 | 4 | 4 | 4 | 4 | 51 |

- **SonarQube Community Build.** Forces : qualité et sécurité du code,
  et suivi de la couverture des tests, utile pour l'objectif de 80 % de
  tests automatisés ; Java, JavaScript, TypeScript et Python couverts ;
  gratuit en auto-hébergement. Limites : l'édition gratuite n'analyse que
  la branch principale ; serveur à héberger (au moins 2 Go de mémoire
  vive). SonarQube Cloud est écarté par le critère éliminatoire : le code
  serait analysé chez un tiers.
- **Semgrep Community Edition.** Forces : léger, règles lisibles. Limites :
  l'édition gratuite analyse une fonction à la fois et ne suit pas les
  données d'un fichier à l'autre (documentation de Semgrep) ; pas de
  suivi de la couverture.
- **Trivy.** Forces : un seul outil pour les failles des dépendances et
  des images, les secrets et les erreurs de configuration de l'IaC.
  Limites : en mars 2026, des versions piégées de Trivy ont volé les
  secrets des chaînes CI qui les utilisaient (CVE-2026-33634, avis de
  l'éditeur Aqua Security). Le risque se réduit en épinglant l'outil par
  version et empreinte (*digest*) et en limitant les secrets visibles
  des jobs.
- **Grype.** Forces : spécialisé dans les failles connues, associé à Syft
  pour produire le SBOM. Limites : ni IaC ni secrets, donc un outil de
  plus à ajouter.
- **gitleaks.** Forces : simple, rapide, s'exécute sur chaque commit et
  sur tout l'historique Git. Limites : ne vérifie pas si un secret trouvé
  est encore valide.
- **TruffleHog.** Forces : peut vérifier si un secret trouvé est encore
  actif. Limites : licence AGPL-3.0 (sans effet pour un usage interne,
  mais à faire valider) ; plus lourd à régler.

**Retenus : SonarQube Community Build, Trivy et gitleaks.** Les
scores de gitleaks et de TruffleHog sont presque égaux : gitleaks est
retenu pour sa simplicité, adaptée à des débutants. GitLab propose aussi
une analyse statique de base et une détection de secrets dans son
édition gratuite : elles peuvent être activées en complément, sans outil
de plus à installer.

### 4.4 Backup et restore (besoin B4)

La base PostgreSQL de GlossaFlow (GSF-DB-001) porte les traitements des
clients ; c'est la comparaison principale.

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| pg_dump (inclus dans PostgreSQL) | 2 | 4 | 5 | 5 | 4 | 46 |
| pgBackRest (MIT) | 5 | 4 | 3 | 5 | 4 | **51** |
| Barman (GPL-3.0) | 5 | 4 | 3 | 4 | 4 | 49 |

- **pg_dump.** Forces : fourni avec PostgreSQL, simple. Limites : copie à
  un instant donné ; tout ce qui a changé depuis la dernière copie est
  perdu (RPO égal à l'intervalle entre deux copies).
- **pgBackRest.** Forces : backups complets et incrémentaux, restauration
  à un instant précis (*point-in-time recovery*), chiffrement, copie
  hors site. Limites : plus long à configurer.
- **Barman.** Forces : mêmes fonctions principales, maintenu par EDB.
  Limites : licence GPL-3.0 et configuration comparable à celle de
  pgBackRest.

**Retenu : pgBackRest**, avec un test de restore automatisé et régulier
dans le pipeline (contrôle demandé en section 3). La restauration à un
instant précis répond directement à la perte de 3 % des transactions
(rapport annuel, p. 5). Pour MongoDB (GSL-DB-001), mongodump suffit
dans un premier temps ; Percona Backup for MongoDB (Apache-2.0) apporte
la restauration à un instant précis ; avec MongoDB Community, il
demande que la réplication soit activée (replica set) et ne fait que des
backups logiques : c'est à prévoir avec la redondance (besoin B8).
Dans les deux cas, une copie chiffrée est gardée hors du site, comme le
demande l'ANSSI (fiche « IT backup »).

**Sauvegarder en continu.** PostgreSQL écrit chaque modification dans un
journal, le WAL (*Write-Ahead Log*). Archiver ce journal entre deux
backups complets revient à sauvegarder en continu, sans copier toute la
base à chaque fois.

- **Fréquence.** Le paramètre `archive_timeout` limite l'âge des données
  non archivées. La documentation de PostgreSQL juge raisonnable une
  valeur d'environ une minute ; beaucoup plus court, il gonfle les
  archives. La perte visée est donc d'environ une minute au maximum.
- **Ressources et espace.** pgBackRest compresse les archives, peut les
  envoyer par lots (mode asynchrone) et ne garder que les parties de
  fichiers modifiées (*block incremental*).
- **Vigilance.** Si l'archivage échoue, PostgreSQL conserve le journal
  et le disque peut se remplir : une alerte est nécessaire (besoin B5).
- **MongoDB.** Percona Backup for MongoDB suit le même principe avec
  l'oplog, le journal de MongoDB, par tranches de 10 minutes par défaut.

Une copie en temps réel sur un second serveur (réplication) réduirait
encore la perte, mais elle ne remplace pas un backup : une suppression
par erreur y est aussitôt recopiée. Elle est étudiée avec la redondance
(besoin B8).

**Où garder les copies : la règle 3-2-1.** La CNIL conseille de disposer
de 3 copies des données, sur 2 supports différents, dont 1 hors ligne,
et de garder au moins un backup sur un site géographiquement distinct.
Application proposée pour les deux bases :

| Copie | Emplacement | Protège contre |
|---|---|---|
| 1. Données en production | Serveur de la base | — |
| 2. Backup | Autre serveur physique que celui de la base | Panne du serveur, suppression par erreur |
| 3. Copie chiffrée hors ligne | Support amovible, débranché après la copie et gardé sur un autre site | Ransomware, incendie ou vol sur le site principal |

La copie hors ligne est forcément plus ancienne que le backup continu :
elle sert de dernier recours. Sa fréquence est à fixer avec la
direction. Un test de restore doit aussi partir de cette copie.

### 4.5 Monitoring et alerting (besoin B5)

L'outil de monitoring actuel n'est pas nommé dans les documents
(hypothèse : un outil limité, rapport annuel p. 4).

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| Prometheus (Apache-2.0) et Grafana (AGPL-3.0) | 5 | 4 | 3 | 5 | 5 | **53** |
| VictoriaMetrics (Apache-2.0) et Grafana | 5 | 4 | 3 | 4 | 4 | 49 |
| Zabbix (AGPL-3.0) | 4 | 4 | 4 | 5 | 5 | 52 |

- **Prometheus et Grafana.** Forces : standard du marché, projet diplômé
  (*graduated*) de la CNCF, alertes avec Alertmanager, dashboards et
  suivi des SLO de la section 3. Limites : langage de requête (PromQL) à
  apprendre.
- **VictoriaMetrics.** Forces : compatible avec Prometheus (mêmes
  fichiers de collecte, mêmes dashboards Grafana), un seul programme à
  installer pour le stockage, version en cluster pour de gros volumes.
  Limites : pour les alertes, il faut ajouter vmalert et Alertmanager ;
  certaines fonctions de rétention sont réservées à l'édition payante ;
  communauté plus petite.
- **Zabbix.** Forces : très adapté aux serveurs physiques et au réseau,
  interface web complète, version 8.0 supportée jusqu'au 30/11/2031.
  Limites : moins orienté vers les métriques des applications et les SLO.

**Retenu : Prometheus et Grafana**, avec Loki (AGPL-3.0) pour centraliser
les logs dans le même Grafana. Les scores de Prometheus et de Zabbix sont
proches : si l'outil actuel de GlossaPro est déjà Zabbix, il peut être
gardé pour les serveurs, Prometheus prenant en charge les applications
(question posée au responsable infrastructure).

**Qui fait quoi ?** Ces outils ne sont pas tous concurrents : chacun
couvre une étape.

| Étape | Outil retenu | Autres outils étudiés |
|---|---|---|
| Collecter sur les serveurs | Grafana Alloy (Apache-2.0) : un seul agent pour les métriques et les logs | OpenTelemetry Collector (Apache-2.0), standard indépendant des éditeurs, utile si des traces sont ajoutées plus tard ; Telegraf (MIT) |
| Stocker les métriques et calculer les alertes | Prometheus | VictoriaMetrics |
| Envoyer les alertes | Alertmanager (Apache-2.0) | — |
| Stocker les logs | Loki | VictoriaLogs (Apache-2.0), plus récent |
| Afficher | Grafana | — |

**Pourquoi Prometheus plutôt que VictoriaMetrics ?** GlossaPro a 14
machines dans son inventaire : ce volume ne justifie pas un outil conçu
pour grandir en cluster, et les équipes trouveront plus facilement de
l'aide et des exemples avec l'outil le plus répandu. Le choix reste
réversible : si le volume ou la durée de conservation augmentent
fortement, VictoriaMetrics peut remplacer Prometheus en reprenant sa
configuration de collecte et les dashboards.

**Réglage à ne pas oublier.** Prometheus ne conserve que 15 jours de
métriques par défaut, alors que les SLO se calculent sur 30 jours
(section 3.3). La durée proposée est de 13 mois, pour comparer un mois à
celui de l'année précédente. L'espace disque est estimé entre 35 et
70 Go, puis mesuré en J1 (document technique, section 5.5).

### 4.6 Registry d'artifacts (besoin B10)

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| Artifactory (en place) | 5 | 3 | 5 | 2 | 4 | 46 |
| Registries de GitLab (paquets et containers) | 4 | 5 | 4 | 5 | 4 | **53** |
| Harbor (Apache-2.0) | 2 | 3 | 3 | 5 | 5 | 41 |

- **Artifactory.** Forces : en place, connu, gère de très nombreux
  formats. Limites : l'édition gratuite ne gère ni npm ni Python, donc
  une édition payante est probable (section 2.3, hypothèse) ;
  intégration avec GitLab et Jenkins « souvent source de conflits »
  (rapport annuel, p. 9).
- **Registries de GitLab.** Forces : inclus dans l'édition gratuite ;
  Maven, npm et PyPI pris en charge, soit les trois langages de la stack,
  ainsi que les images de containers ; mêmes droits d'accès que le code.
  Limites : migration des artifacts existants.
- **Harbor.** Forces : projet diplômé de la CNCF, très solide pour les
  images de containers. Limites : ne gère pas les paquets Maven, npm ou
  Python.

**Retenu : les registries de GitLab**, après la migration vers GitLab CI.
Artifactory passe en lecture seule une fois la dernière application
migrée, puis son abonnement peut être arrêté.

### 4.7 Infrastructure as Code et configuration (besoin B6)

| Option | Besoin ×3 | Existant ×3 | Prise en main ×2 | Coût ×2 | Sécurité ×2 | Total |
|---|---|---|---|---|---|---|
| Ansible seul (en place, GPL-3.0) | 3 | 5 | 4 | 5 | 4 | 50 |
| Ansible et OpenTofu (MPL-2.0) | 5 | 4 | 3 | 5 | 4 | **51** |
| Ansible et Terraform | 5 | 4 | 3 | 3 | 4 | 47 |

- **Ansible seul.** Forces : déjà en place ; décrit la configuration des
  serveurs dans des fichiers versionnés. Limites : peu adapté à la
  création des machines elles-mêmes et sans état de l'infrastructure.
- **Ansible et OpenTofu.** Forces : OpenTofu crée les machines et les
  réseaux, Ansible les configure ; OpenTofu est open source, né à la
  Linux Foundation et entré à la CNCF en 2025. Limites : un outil de
  plus à apprendre ; utile seulement si l'infrastructure se pilote par
  API (hyperviseur ou cloud).
- **Ansible et Terraform.** Mêmes forces techniques, mais Terraform est
  passé en 2023 à une licence qui restreint l'usage (BSL 1.1).

**Retenu : Ansible tout de suite, OpenTofu ensuite.** Première étape :
placer les scripts des Ops et la configuration dans Git, sous forme de
playbooks Ansible, à la place des outils propriétaires incompatibles
avec Git (rapport annuel, p. 7). OpenTofu s'ajoute quand les machines
virtuelles ou le cloud se pilotent par API (la nature des 14 machines
reste à confirmer).

### 4.8 Autres choix, en bref

| Sujet (besoin) | Options étudiées | Retenu et pourquoi |
|---|---|---|
| Gestion des secrets (B3) | Variables protégées et masquées de GitLab ; OpenBao (MPL-2.0) ; HashiCorp Vault (licence BSL) | D'abord les variables protégées de GitLab (immédiat, sans outil) ; ensuite OpenBao, fork ouvert de Vault, pour un coffre par environnement (ANSSI, fiche DevSecOps). |
| Hébergement et scalabilité (B8) | Machines virtuelles avec Ansible et un load balancer ; Kubernetes ; cloud public | D'abord la redondance des composants critiques et un load balancer sur l'infrastructure actuelle ; Kubernetes ou le cloud ensuite, une fois les équipes formées (60 % peu à l'aise avec le cloud). |
| Contrôle d'accessibilité (B12) | axe-core (MPL-2.0) ; pa11y (LGPL-3.0) | axe-core, moteur utilisé aussi par l'administration britannique pour ses contrôles ; pa11y peut l'appeler, et reste une alternative. |
| Cache de GlossaLearn | Redis 8 (RSALv2, SSPLv1 ou AGPLv3) ; Valkey (BSD-3) | Valkey, fork de Redis sous licence permissive, version 9.2 supportée jusqu'au 19/11/2031 ; compatibilité avec l'usage actuel à tester. |
| Base de GlossaLearn | MongoDB (SSPL) ; FerretDB (Apache-2.0) | MongoDB conservé : la licence SSPL vise surtout la fourniture de MongoDB comme service à des tiers, ce que GlossaPro ne fait pas (à faire valider) ; FerretDB reste une piste si la licence devenait un frein. |
| Deux bases de données différentes | Garder PostgreSQL et MongoDB ; tout regrouper sur PostgreSQL | Les deux sont gardées : regrouper demanderait de modifier le code de GlossaLearn (hors périmètre) et de migrer ses données. Évolution à étudier : une seule base à maintenir et à sauvegarder, PostgreSQL sachant aussi stocker des documents (type `jsonb`). Les documents fournis n'expliquent pas le choix de deux bases. |

### Sources de la section 4

[ASQ, Decision Matrix](https://asq.org/quality-resources/decision-matrix) ;
dépôts GitHub officiels des projets (licence et activité, consultés le
14/12/2026) ; [endoflife.date](https://endoflife.date/) pour Zabbix et
Valkey ; documentation de GitLab ([package
registry](https://docs.gitlab.com/user/packages/package_registry/),
[container
registry](https://docs.gitlab.com/user/packages/container_registry/),
[SAST](https://docs.gitlab.com/user/application_security/sast/),
[détection de secrets dans le
pipeline](https://docs.gitlab.com/user/application_security/secret_detection/pipeline/)) ;
[Semgrep, analyse inter-fichiers](https://docs.semgrep.dev/semgrep-code/semgrep-pro-engine-intro) ;
[Aqua Security, attaque de la chaîne d'approvisionnement de
Trivy](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know) ;
[Percona Backup for MongoDB, versions prises en charge](https://docs.percona.com/percona-backup-mongodb/details/versions.html)
et [point-in-time recovery](https://docs.percona.com/percona-backup-mongodb/features/point-in-time-recovery.html) ;
PostgreSQL, [continuous archiving](https://www.postgresql.org/docs/current/continuous-archiving.html),
[paramètres du WAL](https://www.postgresql.org/docs/current/runtime-config-wal.html)
et [types JSON](https://www.postgresql.org/docs/current/datatype-json.html) ;
[pgBackRest, guide utilisateur](https://pgbackrest.org/user-guide.html) ;
[CNIL, sauvegarder](https://www.cnil.fr/fr/securite-sauvegarder-et-prevoir-la-continuite-dactivite) ;
[Prometheus, stockage](https://prometheus.io/docs/prometheus/latest/storage/) ;
VictoriaMetrics, [version simple](https://docs.victoriametrics.com/victoriametrics/single-server-victoriametrics/)
et [édition Enterprise](https://docs.victoriametrics.com/victoriametrics/enterprise/) ;
[Grafana Alloy](https://grafana.com/docs/alloy/latest/) ;
[OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
(consultés le 15/12/2026) ;
[CNCF, projets](https://www.cncf.io/projects/) ; ANSSI, guide start-up
(fiche 6) et fiches « Back to basics » DevSecOps et IT backup.

**À retenir.** La stratégie retenue réduit le nombre d'outils au lieu
d'en ajouter : GitLab porte le code, le pipeline, les registries et les
premiers contrôles de sécurité, à la place de Jenkins et d'Artifactory.
Les manques prioritaires sont comblés par des outils open source
maintenus : SonarQube, Trivy et gitleaks pour la sécurité, pgBackRest
pour les backups, Prometheus, Grafana et Loki pour le monitoring.
L'IaC commence par Ansible, déjà en place. Les changements plus lourds
(OpenTofu, Kubernetes, cloud) attendent la montée en compétences.

## 5. Conclusion

<!-- Consigne du modèle : synthétiser les principaux constats ; mettre en
évidence les priorités d'action ; introduire les orientations développées
dans le document technique et la proposition de processus DevOps. À
rédiger en dernier. -->

**Principaux constats.** Les briques techniques de GlossaPro sont
actuelles et maintenues, mais leurs versions ne sont pas suivies. Les
difficultés viennent de la manière de livrer et d'exploiter : des
transmissions manuelles entre équipes, seulement 3 étapes automatisées
sur 11 (build, unit tests et publication), des contrôles de sécurité
manuels, aucun backup décrit et un monitoring limité. Ces faiblesses
expliquent les chiffres du rapport annuel : deployments quatre fois plus
longs que prévu, incidents résolus en 4 h au lieu d'une heure, données
perdues et clients mécontents.

**Priorités d'action.** Elles sont classées de la plus urgente à la
plus longue à mettre en place : protéger d'abord, accélérer ensuite,
transformer enfin.

| Priorité | Action | Besoins | Outils retenus (section 4) |
|---|---|---|---|
| 1 | Corriger les 5 failles urgentes ; sortir les secrets des scripts et les détecter à chaque commit | B3 | Variables protégées de GitLab, gitleaks |
| 1 | Mettre en place des backups automatisés, en continu pour PostgreSQL, et un test de restore régulier | B4 | pgBackRest, mongodump, règle 3-2-1 avec copie chiffrée hors ligne et hors site |
| 1 | Centraliser le monitoring et les alertes | B5 | Prometheus, Grafana, Loki |
| 2 | Automatiser la chaîne, du commit à la production, avec tests et contrôles de sécurité ; release en production déclenchée par une personne | B1, B2, B3 | GitLab CI, SonarQube, Trivy |
| 2 | Placer les scripts et la configuration des Ops dans Git | B6 | Ansible |
| 2 | Remplacer les cinq approbations par des contrôles automatiques et une revue proportionnée au risque ; définir le chemin des hotfixes | B7, B9 | GitLab CI (merge request acceptée seulement si le pipeline réussit) |
| 3 | Regrouper les outils : registries de GitLab à la place d'Artifactory, arrêt de Jenkins | B10 | GitLab |
| 3 | Auditer l'accessibilité et la contrôler à chaque livraison | B12 | Audit RGAA, axe-core |
| 3 | Doubler les composants critiques et répartir la charge | B8 | Ansible, load balancer |
| 4 | Piloter l'infrastructure par API, coffre de secrets, réduction de l'empreinte écologique, inventaire cryptographique | B6, B3, B13, B14 | OpenTofu, OpenBao, mesures RGESN |
| 1 à 4 | Former les équipes à chaque étape (tests automatisés, IaC, cloud) | B11 | — |

Chaque action sera suivie avec les indicateurs de la section 3.3 : les
5 métriques DORA et les objectifs du rapport annuel.

**Orientations pour la suite.**

- Le document technique détaillera l'architecture IaC, le pipeline
  cible, la gestion sécurisée des données et le plan de mise en œuvre,
  avec son calendrier, ses responsables et ses ressources.
- La proposition de processus DevOps décrira l'organisation cible des
  équipes, leurs rôles et leurs rituels, les quick wins, l'accompagnement
  du changement et la formation, ainsi que les critères d'évaluation de
  la transformation.
- Les hypothèses signalées dans ce rapport seront validées avec le
  responsable infrastructure avant la mise en œuvre.

## Annexes

<!-- Consigne du modèle : documents complémentaires (modèles, diagrammes de
processus, études de cas). -->
