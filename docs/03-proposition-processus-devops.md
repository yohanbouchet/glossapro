# Proposition de processus DevOps

GlossaPro — transformation DevOps · Brouillon

## 1. Introduction

<!-- Consigne du modèle : contexte global et objectifs de la proposition ;
présenter brièvement les défis identifiés et les raisons pour lesquelles
une transformation DevOps est nécessaire. Public : responsables d'équipes
et direction. À rédiger en dernier. -->

## 2. Diagnostic et orientations stratégiques

<!-- Consigne du modèle : rappel des problématiques clés de l'audit ;
orientations stratégiques retenues et leur justification ; périmètre de la
transformation (ce qui est inclus, ce qui est hors périmètre). -->

**Rappel du diagnostic.** Le rapport d'analyse montre que les
technologies de GlossaPro sont actuelles et maintenues, mais que la façon
de livrer freine l'entreprise. Il pose cinq problématiques
(rapport, section 3.2) :

| N° | Problématique | Chiffre clé |
|---|---|---|
| P1 | Livrer plus vite, sans transmissions manuelles | Deployment en 8 h pour 2 h visées ; 24 h d'approbation |
| P2 | Trouver défauts et failles avant la production | 40 % de tests automatisés ; 15 failles critiques |
| P3 | Tenir les performances promises pendant les pics | GlossaLearn à 85 % de disponibilité pour 99,5 % visés |
| P4 | Détecter vite un incident et rétablir en moins d'une heure | Détection après 1 h ; résolution en 4 h |
| P5 | Faire travailler Dev et Ops avec les mêmes outils | Scripts des Ops hors de Git ; Integration Team de 2 personnes qui porte 43 % du process time |

La cause commune est organisationnelle autant que technique : Dev et Ops
travaillent en silos et se passent le travail par messages, et les
contrôles arrivent en fin de chaîne.

**Orientations retenues.** Trois orientations, dans cet ordre :

1. **Protéger d'abord** : sécurité, backups testés et monitoring. Ces
   actions réduisent les risques les plus graves (perte de données,
   fuite, panne non vue) et ne dépendent pas du reste.
2. **Accélérer ensuite** : un pipeline automatisé du commit à la
   production, avec tests et contrôles de sécurité, et une revue
   proportionnée au risque à la place des cinq approbations.
3. **Transformer enfin** : regrouper les outils, doubler les composants
   critiques, former les équipes, puis piloter l'infrastructure par API
   et préparer le cloud.

**Justification.** Cet ordre suit la situation de GlossaPro : une
entreprise en croissance, dont les équipes ont des compétences DevOps
limitées (60 % peu à l'aise avec le cloud) et dont six personnes sur
dix-neuf débutent. Une transformation par étapes, avec des résultats
visibles dès les premières semaines, est plus facile à adopter qu'un
changement d'outils et d'organisation en une seule fois. GitLab, déjà en
place, devient la plateforme unique, ce qui réduit le nombre d'outils au
lieu d'en ajouter.

**Les orientations vues par le cadre CALMS.** CALMS (Culture,
Automation, Lean, Measurement, Sharing) sert ici de grille de contrôle :
chaque orientation doit couvrir les cinq dimensions d'une démarche
DevOps, et pas seulement l'outillage
([Atlassian, cadre CALMS](https://www.atlassian.com/fr/devops/frameworks/calms-framework)).

| Pilier | Ce qu'il veut dire chez GlossaPro | Actions de la proposition | Besoins |
|---|---|---|---|
| Culture | Responsabilité partagée de la production ; fin des silos Dev et Ops | Équipes produit avec Dev et Ops ensemble ; post-mortems sans recherche de coupable (section 3) | B11, P5 |
| Automation | Ce qui est répétitif est fait par le pipeline | GitLab CI, tests et contrôles de sécurité automatiques, Ansible pour la configuration | B1, B2, B3, B6 |
| Lean | Supprimer les attentes et les transmissions | Une revue au lieu de cinq approbations ; notifications automatiques à la place des messages S07 et S10 | B7, P1 |
| Measurement | Décider avec des chiffres | Les 5 métriques DORA, les SLO et les objectifs du rapport annuel (rapport, section 3.3) | B5 |
| Sharing | Les mêmes outils et la même information pour tous | Un seul GitLab, scripts des Ops dans Git, documentation commune, retours d'expérience partagés | B6, B10 |

Aucun pilier n'est vide. Le plus difficile est la culture : elle ne
s'achète pas avec un outil, d'où la place donnée à l'organisation et à
l'accompagnement (section 3).

**Périmètre de la transformation.**

- Inclus : la chaîne de livraison des deux produits, l'organisation et
  les rituels des équipes Dev et Ops, les contrôles de sécurité, les
  backups, le monitoring, la gestion des secrets et de la configuration,
  l'accessibilité et l'impact écologique de la chaîne.
- Hors périmètre : le code des applications et leurs performances de
  traitement ; la migration complète vers le cloud et le passage à
  Kubernetes, qui demandent d'abord une montée en compétences ;
  l'objectif d'un niveau « elite » de DORA dès la première année.

## 3. Nouvelle structure organisationnelle

<!-- Consigne du modèle : structure proposée ; rôles et responsabilités de
chaque profil ; modalités de collaboration (rituels, outils de
communication, processus de décision) ; plan d'accompagnement au
changement et de formation des équipes. -->

## 4. Stratégie d'automatisation et d'amélioration des processus

<!-- Consigne du modèle : quick wins et actions prioritaires ; solutions
pour les pipelines CI/CD et l'outillage d'automatisation ; approche
itérative (jalons, cycles de feedback, ajustements) ; plan d'intégration
des solutions nouvelles avec les outils et processus existants. -->

### 4.1 Quick wins

Un quick win donne un résultat visible en peu de temps, sans gros
investissement : il montre aux équipes et à la direction que la
transformation sert à quelque chose. Pour les choisir, les actions du
rapport sont classées dans une matrice impact × effort (PICK chart, outil
de priorisation du Lean) : fort impact et faible effort, c'est
*Implement* (à faire tout de suite) ; fort impact et effort élevé,
*Challenge* (projet à planifier) ; faible impact et faible effort,
*Possible* ; faible impact et effort élevé, *Kill* (à abandonner,
« Kick to kerb » dans la fiche citée)
([TU Dublin, PICK Chart](https://www.tudublin.ie/media/about/lean-hub/PICK-Chart-V0.2-PDCA-ALL.pdf)).

```mermaid
quadrantChart
  title Actions classées par impact et effort (positions indicatives)
  x-axis Effort faible --> Effort élevé
  y-axis Impact faible --> Impact élevé
  quadrant-1 Challenge
  quadrant-2 Implement
  quadrant-3 Possible
  quadrant-4 Kill
  QW1 Revue unique: [0.15, 0.9]
  QW2 Notifications: [0.2, 0.75]
  QW3 Détection secrets et SAST: [0.25, 0.85]
  QW4 Secrets protégés: [0.35, 0.8]
  QW5 Scripts Ops dans Git: [0.3, 0.6]
  QW6 Test de restore: [0.2, 0.7]
  Pipeline GitLab CI complet: [0.8, 0.9]
  Monitoring centralisé: [0.65, 0.8]
  Backups automatisés: [0.6, 0.85]
  Redondance et load balancer: [0.85, 0.7]
  Redis vers Valkey: [0.35, 0.3]
```

Les positions sont une estimation qualitative, à revoir avec les
équipes. Aucune action du rapport ne tombe dans *Kill* : toutes
répondent à un besoin priorisé.

| N° | Quick win | Impact | Effort | Problèmes et besoins |
|---|---|---|---|---|
| QW1 | Remplacer les cinq approbations par **une revue par un pair et un pipeline vert obligatoire** | Élevé : jusqu'à 24 h d'attente en moins | Faible : décision de la direction et réglage de GitLab | P1, B7 |
| QW2 | Remplacer les messages manuels S07 et S10 par des **notifications automatiques** : en fin de build, l'outil de CI prévient l'équipe suivante ; le changement de statut du ticket Jira la prévient aussi | Élevé : deux transmissions manuelles en moins (4 h de retard au dernier deployment majeur) | Faible : réglage d'outils déjà en place | P1, B1 |
| QW3 | Activer à chaque commit la **détection de secrets** (gitleaks, plus celle de GitLab) et l'**analyse statique** de base de GitLab | Élevé : failles et secrets vus avant la production | Faible : modèles fournis par GitLab, gratuits | P2, B3 |
| QW4 | **Sortir les secrets** des scripts et des configurations, les ranger dans le coffre de l'outil qui les utilise (variables protégées de GitLab, identifiants de Jenkins tant qu'il reste en place), puis changer ceux qui ont été exposés | Élevé : risque de fuite réduit | Faible à moyen : inventaire, puis renouvellement | P2, B3 |
| QW5 | Ranger les **scripts des Ops dans un dépôt Git** | Moyen : historique, partage, relecture | Faible | P5, B6 |
| QW6 | Faire un **premier exercice de restore** de la base PostgreSQL sur un serveur de test, et le chronométrer | Élevé : prouve qu'on sait restaurer et mesure le délai réel | Faible : une demi-journée de l'équipe Ops (estimation) | P4, B4 |

Précisions de mise en œuvre :

- **QW1.** Dans l'édition gratuite de GitLab, une approbation n'est pas
  bloquante : il faut l'édition Premium pour imposer un nombre
  d'approbations. La revue unique s'obtient donc avec deux réglages
  gratuits : une branche principale protégée, où seuls les Maintainers
  fusionnent, et l'option « Pipelines must succeed », qui refuse la
  fusion tant que le pipeline n'est pas vert. L'édition utilisée par
  GlossaPro est à confirmer. Ce choix suit DORA : la revue par un pair
  et les contrôles automatiques remplacent avantageusement les
  approbations extérieures à l'équipe
  ([DORA, Streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/)).
- **QW4 avant QW5.** Les scripts sont analysés par gitleaks **avant**
  leur premier commit : un secret entré dans l'historique de Git y
  reste, même supprimé ensuite.
- **QW6.** Le délai mesuré devient la base de départ du RTO (Recovery
  Time Objective, durée maximale d'arrêt acceptée) ; l'objectif reste
  fixé par la direction.

### 4.2 Actions prioritaires

Les actions plus lourdes (*Challenge*) sont des projets planifiés. Elles
reprennent les priorités du rapport (section 5) ; le document technique
en donne l'architecture, le calendrier, les responsables et les
ressources.

| Priorité | Action | Outils retenus |
|---|---|---|
| 1 | Corriger les 5 failles urgentes | — |
| 1 | Backups automatisés, copie chiffrée hors site, test de restore régulier | pgBackRest |
| 1 | Monitoring et alertes centralisés | Prometheus, Grafana, Loki |
| 2 | Pipeline automatisé du commit à l'integration environment, avec tests et contrôles de sécurité | GitLab CI, SonarQube, Trivy, gitleaks |
| 2 | Configuration des serveurs décrite dans Git | Ansible |
| 2 | Chemin court et contrôlé pour les hotfixes | GitLab CI |
| 3 | Registries de GitLab à la place d'Artifactory ; arrêt de Jenkins | GitLab |
| 3 | Audit d'accessibilité, puis contrôle à chaque livraison | Audit RGAA, axe-core |
| 3 | Composants critiques doublés et charge répartie | Ansible, load balancer |
| 3 | Formation des équipes | Section 3 |
| 4 | Infrastructure pilotée par API, coffre de secrets, mesures d'écoconception, inventaire cryptographique | OpenTofu, OpenBao, RGESN |

### 4.3 Solutions pour le pipeline et l'automatisation

Les outils ont été comparés dans le rapport d'analyse (section 4), avec
une grille pondérée et des critères éliminatoires. En résumé :

- **GitLab CI** porte le pipeline : GitLab est déjà le dépôt de code, et
  un seul outil remplace la paire Jenkins et Artifactory.
- **Les contrôles de sécurité** sont automatiques à chaque merge
  request : gitleaks (secrets), SonarQube (analyse statique), Trivy
  (dépendances et images, épinglé par digest).
- **Ansible**, déjà présent, décrit la configuration des serveurs dans
  Git ; OpenTofu viendra ensuite pour créer l'infrastructure par API.
- Toutes ces briques sont open source et maintenues : pas de coût de
  licence, mais un temps de prise en main, prévu dans le plan de
  formation.

Le dépôt de démonstration associé à cette proposition montre un premier
pipeline sur GitHub Actions, avec les mêmes contrôles ; son README
explique comment le transposer dans GitLab CI.

### 4.4 Approche itérative : jalons et cycles de feedback

La transformation avance par jalons. Chacun a un critère de sortie
vérifiable : on ne passe au suivant que lorsqu'il est atteint.

| Jalon | Contenu | Critère de sortie |
|---|---|---|
| J0 · Quick wins | QW1 à QW6 ; première mesure des métriques DORA | Les 6 quick wins sont en place ; les valeurs de départ sont connues |
| J1 · Protéger | Actions de priorité 1 | Aucun secret détecté dans les dépôts ; backup quotidien et restore testé ; alertes centralisées |
| J2 · Accélérer | Actions de priorité 2, d'abord sur une application pilote, puis sur les autres | Deployment en intégration sans intervention manuelle ; tests et contrôles de sécurité bloquants |
| J3 · Regrouper et fiabiliser | Actions de priorité 3 | Jenkins et Artifactory arrêtés ; audit RGAA fait ; composants critiques doublés |
| J4 · Transformer | Actions de priorité 4 | Infrastructure décrite en code ; secrets dans un coffre centralisé |

**Cycles de feedback.**

- Les métriques DORA et les SLO sont relus chaque mois : ils montrent si
  une étape accélère la livraison sans la rendre moins stable.
- Chaque jalon se termine par une rétrospective : ce qui a marché, ce
  qui bloque, ce qu'on change pour le jalon suivant.
- Les ajustements (ordre des actions, outils, objectifs) sont décidés
  avec la direction technique et notés dans le plan.

### 4.5 Intégration avec les outils et processus existants

Pas de changement brutal : l'ancien et le nouveau cohabitent le temps de
la transition.

- **Jenkins et GitLab CI.** Les pipelines passent dans GitLab CI une
  application à la fois. Jenkins continue de construire les autres et
  s'arrête quand la dernière a migré.
- **Artifactory.** Il reste en lecture seule pendant la transition, pour
  les versions déjà publiées, puis il est arrêté.
- **Jira** est gardé pour les tickets ; il est relié à GitLab pour
  suivre un changement du ticket jusqu'à la production.
- **Ansible** reprend les scripts existants des Ops, à partir du dépôt
  Git créé en QW5.
- **Monitoring.** Si GlossaPro utilise déjà Zabbix pour les serveurs, il
  peut être gardé ; Prometheus prend en charge les applications et les
  SLO.

## 5. Critères d'évaluation et bonnes pratiques

<!-- Consigne du modèle : critères d'évaluation et d'acceptation des
nouvelles solutions DevOps ; métriques de suivi de la performance des
processus ; bonnes pratiques en sécurité, accessibilité numérique et impact
écologique ; processus de revue et d'amélioration continue. -->

## 6. Conclusion

<!-- Consigne du modèle : points clés et bénéfices attendus ; prochaines
étapes, responsabilités et conditions de succès de la transformation. À
rédiger en dernier. -->

## Annexes

<!-- Consigne du modèle : diagrammes organisationnels, plans de formation,
exemples de chartes d'équipe, études de cas. -->
