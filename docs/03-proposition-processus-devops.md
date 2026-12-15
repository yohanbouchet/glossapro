# Proposition de processus DevOps

GlossaPro — transformation DevOps · Brouillon

## 1. Introduction

<!-- Consigne du modèle : contexte global et objectifs de la proposition ;
présenter brièvement les défis identifiés et les raisons pour lesquelles
une transformation DevOps est nécessaire. Public : responsables d'équipes
et direction. À rédiger en dernier. -->

**L'essentiel.** GlossaPro peut livrer plus vite et plus sûrement sans
tout changer d'un coup. Cette proposition s'appuie sur GitLab, déjà en
place, rapproche les équipes Dev et Ops, et avance par cinq jalons, de
J0 à J4 : d'abord ce qui protège, ensuite ce qui accélère, enfin ce qui
transforme. Les premières actions demandent peu d'effort et aucun poste
n'est supprimé.

**Contexte.** GlossaPro édite GlossaFlow (traduction automatique) et
GlossaLearn (apprentissage des langues). L'entreprise grandit vite, et
sa façon de livrer n'a pas suivi. Le rapport d'analyse a mesuré les
conséquences :

- un deployment prend 8 h au lieu des 2 h visées, et attend 24 h en
  moyenne l'approbation de cinq personnes ;
- 60 % des tests restent manuels, et 10 bugs critiques ont été trouvés
  en production après le dernier deployment ;
- la dernière analyse de sécurité a révélé 15 failles critiques, dont 5
  urgentes ;
- un incident est détecté après une heure et résolu en 4 h, et des
  données ont déjà été perdues.

**Pourquoi une transformation DevOps ?** Ces difficultés ont une cause
commune : Dev et Ops travaillent séparément et se transmettent le
travail à la main. Ajouter un outil ne suffirait pas. Il faut changer
ensemble l'organisation, les processus et les outils.

**Objectifs de ce document.**

1. Proposer une organisation où Dev et Ops partagent la responsabilité
   de la production.
2. Définir les actions, leur ordre et les critères pour passer d'une
   étape à la suivante.
3. Donner à la direction les éléments pour décider et suivre les
   progrès.

**À qui s'adresse-t-il ?** À la direction et aux responsables d'équipes.

| Pour savoir | Lire |
|---|---|
| Où va GlossaPro et pourquoi | Section 2 |
| Ce qui change pour les équipes | Section 3 |
| Par quoi commencer et dans quel ordre | Section 4 |
| Comment mesurer les progrès | Section 5 |
| Ce que la direction doit décider | Section 6 |

Le rapport d'analyse contient les constats détaillés, les comparaisons
d'outils et les sources. Le document technique décrit l'architecture et
le plan de mise en œuvre en détail. Un glossaire est en annexe C.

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
   critiques, puis piloter l'infrastructure par API et préparer le cloud.

La formation accompagne chaque étape, au moment où la compétence sert
(section 3.4).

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
ensemble, les orientations doivent couvrir les cinq dimensions d'une
démarche DevOps, et pas seulement l'outillage
([Atlassian, cadre CALMS](https://www.atlassian.com/fr/devops/frameworks/calms-framework)).

| Pilier | Ce qu'il veut dire chez GlossaPro | Actions de la proposition | Besoins (B) et problématiques (P) |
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
  Kubernetes, avec la scalabilité automatique, qui demandent d'abord une
  montée en compétences ;
  l'objectif d'un niveau « elite » de DORA dès la première année.

## 3. Nouvelle structure organisationnelle

<!-- Consigne du modèle : structure proposée ; rôles et responsabilités de
chaque profil ; modalités de collaboration (rituels, outils de
communication, processus de décision) ; plan d'accompagnement au
changement et de formation des équipes. -->

### 3.1 Structure proposée

La structure s'inspire de Team Topologies, une méthode qui distingue les
équipes selon leur mission
([Team Topologies, key concepts](https://teamtopologies.com/key-concepts)).
Elle est allégée pour les 19 personnes des équipes techniques : aucun
poste n'est supprimé, ce sont les missions qui évoluent.

```mermaid
flowchart TD
  CTO["Maryam Karim, CTO<br/>Valide orientations, priorités et budget"]
  RI["Diego, responsable infrastructure<br/>Arbitre et valide les jalons"]
  ED["Expert DevOps<br/>Pilote la transformation"]
  GL["Équipe produit GlossaLearn<br/>9 Dev et UX + 1 référent Ops"]
  GF["Équipe produit GlossaFlow<br/>5 Dev et UX + 1 référent Ops"]
  PF["Équipe plateforme · 3 personnes<br/>Integration Team + Mathieu"]
  CTO --> RI
  RI --> ED
  RI --> GL
  RI --> PF
  RI --> GF
  GL -. "utilise le pipeline<br/>et les outils" .-> PF
  GF -. "utilise le pipeline<br/>et les outils" .-> PF
```

**Lecture du schéma.** Trait plein : lien hiérarchique. Trait pointillé :
les équipes produit utilisent, en libre-service, le pipeline et les outils
fournis par l'équipe plateforme. Les trois équipes et l'Expert DevOps
dépendent de Diego, rattaché à Maryam Karim. L'Expert DevOps accompagne
les équipes sans les diriger.

| Équipe | Aujourd'hui | Demain | Mission |
|---|---|---|---|
| GlossaLearn (équipe produit) | 9 Dev et UX | Les mêmes, plus 1 référent Ops | Développer, livrer et suivre son produit en production |
| GlossaFlow (équipe produit) | 5 Dev et UX | Les mêmes, plus 1 référent Ops | Développer, livrer et suivre son produit en production |
| Équipe plateforme | Integration Team (2) et Mathieu | 3 personnes | Fournir le pipeline, les backups, le monitoring et la configuration des serveurs en libre-service |

Les deux référents Ops sont les deux autres membres de la Production
Team. Ils rejoignent les équipes produit au quotidien et gardent un lien
fort avec l'équipe plateforme.

**L'Expert DevOps.** Ce poste, récent, s'ajoute aux 19 personnes du schéma
organisationnel. Il porte la feuille de route : préparer les jalons,
construire le premier pipeline avec l'équipe plateforme, former et suivre
les indicateurs. Il ne devient pas un passage obligé : les équipes
appliquent elles-mêmes les changements. Un suppléant, nommé dès J0 dans
l'équipe plateforme, peut reprendre la feuille de route en cas d'absence
ou de départ ; cette équipe la reprend entièrement à la fin de J4.

**Pourquoi pas une « équipe DevOps » à part ?** Elle ajouterait un
troisième silo entre Dev et Ops, et donc un passage de relais de plus.
DevOps Topologies classe ce modèle parmi les organisations à éviter
(« DevOps Team Silo »,
[DevOps Topologies](https://web.devopstopologies.com/)).

**Règle des deux personnes.** Chaque tâche critique est maîtrisée par au
moins deux personnes : release en production, restore, gestion des
secrets, maintenance du pipeline. Aujourd'hui, GlossaPro dépend d'un seul
expert Ops (Mathieu) et d'un seul expert Dev (Ahmed). Les deux référents
Ops se remplacent donc l'un l'autre, et chaque procédure critique est
écrite, puis testée par une personne qui ne l'a pas rédigée.

**Une mise en place progressive.** Les releases ne s'arrêtent pas pendant
le changement :

- en J0, les référents Ops, le référent sécurité et les suppléants sont
  nommés ;
- jusqu'à J2, l'Integration Team et la Production Team continuent les
  deployments, les integration tests et les releases comme aujourd'hui,
  en binôme avec les équipes produit ;
- en J2, dès que le pipeline d'une application est validé, son équipe
  produit prend la main sur ses releases.

**Point de vigilance.** En J1 et J2, l'équipe plateforme met en place les
nouveaux outils tout en gardant une partie des tâches manuelles. Sa
charge est donc relue à chaque revue mensuelle ; si elle est trop forte,
on décale une action plutôt que d'en mener trop à la fois.

### 3.2 Rôles et responsabilités

| Profil | Ce qui change | Responsabilités |
|---|---|---|
| CTO (Maryam Karim) | Suit la transformation par jalons | Valide les priorités, le budget, le RTO et le RPO |
| Responsable infrastructure (Diego) | Soutient la transformation auprès des équipes | Arbitre entre les équipes, valide le passage d'un jalon à l'autre, propose le budget |
| Expert DevOps | Rôle nouveau, rattaché à Diego | Pilote la transformation : feuille de route, premier pipeline, formation, suivi des indicateurs |
| Product Owner (rôle cité, absent de l'organigramme) | Un par produit, à nommer | Fixe les priorités du produit, y compris fiabilité, sécurité et accessibilité |
| Développeurs backend et frontend | Ne s'arrêtent plus au code | Écrivent les tests automatisés, relisent les merge requests, suivent leur application après la release |
| UX designers | Associés dès la conception et jusqu'aux tests | Intègrent l'accessibilité dans les maquettes et dans les critères d'acceptation |
| Référents Ops (2) | Travaillent dans les équipes produit | Préparent la production avec les Dev : monitoring, alertes, backups, procédures |
| Équipe plateforme (3) | Ne déploie plus à la main pour les autres | Maintient le pipeline et les outils, aide les équipes à les utiliser |
| Ahmed et Mathieu | Appui aux autres équipes | Forment en binôme, l'un côté Dev, l'autre côté Ops |

Deux manques relevés par le rapport (section 2.2) reçoivent une réponse :

- **Les services Python.** Chaque équipe produit devient responsable du
  sien : GSF-BACK-002 pour GlossaFlow, GSL-BACK-002 pour GlossaLearn. La
  direction devra choisir entre former un développeur et recruter.
- **La sécurité.** Un référent et son suppléant sont nommés dans
  l'équipe plateforme. Ils suivent les alertes des scans ; chaque équipe
  produit corrige les failles de son application.

### 3.3 Modalités de collaboration

**Quatre rituels légers**, ajoutés aux habitudes actuelles des équipes :

| Rituel | Quand | Participants | Résultat |
|---|---|---|---|
| Revue des métriques | Chaque mois | Expert DevOps (animation), Diego, Product Owners, un membre de chaque équipe | Métriques DORA et SLO relus, une à trois actions décidées |
| Rétrospective de jalon | À la fin de chaque jalon | Toutes les équipes, avec l'Expert DevOps | Ce qu'on garde, ce qu'on change |
| Post-mortem sans recherche de coupable | Après chaque incident majeur | Les personnes concernées, Dev et Ops | Causes, actions correctives et responsables, par écrit |
| On-call partagé | Rotation à définir | Ops et développeurs expérimentés | Une personne joignable et un suppléant |

- **Post-mortem.** Il cherche les causes d'un incident sans accuser une
  personne ou une équipe
  ([Google, SRE Book](https://sre.google/sre-book/postmortem-culture/)).
- **On-call.** Pour une rotation 24 h/24 et 7 j/7 avec un suppléant, Google
  estime qu'il faut au moins huit personnes
  ([SRE Book](https://sre.google/sre-book/being-on-call/)). GlossaPro a
  cinq Ops : il faudrait au moins trois développeurs en plus. La
  proposition est donc de commencer aux heures ouvrées, puis d'élargir si
  le besoin des clients le justifie. En dehors de ces heures, il s'agit
  d'une astreinte au sens du Code du travail : compensation obligatoire,
  salariés prévenus à l'avance (15 jours si aucun accord ne fixe le
  délai) et repos à respecter
  ([Service Public](https://www.service-public.gouv.fr/particuliers/vosdroits/F20873)).
  Sa mise en place est à préparer avec les ressources humaines.

**Outils de communication.**

- Jira pour les priorités et les tickets.
- GitLab pour le code, les revues, la configuration et la documentation
  technique.
- Un canal commun à Dev et Ops par produit, dans la messagerie de
  l'entreprise (outil à confirmer), pour les notifications du pipeline et
  les alertes.

**Qui décide ?** Une décision est prise au plus près du travail, et
remonte seulement si son risque l'exige.

| Décision | Qui décide | Condition |
|---|---|---|
| Fusionner un changement courant | Un pair de l'équipe produit, avec le rôle Maintainer | Pipeline vert |
| Fusionner un changement à risque (base de données, droits d'accès, infrastructure) | Le même pair, plus un référent Ops | Pipeline vert et retour arrière préparé |
| Lancer une release en production | L'équipe produit | Pipeline vert et tests en intégration réussis |
| Livrer un hotfix | L'équipe produit et son référent Ops | Mêmes contrôles automatiques ; post-mortem si l'incident est majeur |
| Changer un outil commun | L'équipe plateforme, avec l'accord de Diego | Grille de la section 5.1 |
| Changer une priorité, un budget ou un objectif | Maryam Karim | Proposition de Diego |

### 3.4 Accompagnement au changement et formation

L'accompagnement suit le modèle ADKAR, qui décrit les cinq étapes par
lesquelles une personne adopte un changement
([Prosci, ADKAR](https://www.prosci.com/methodology/adkar)). Il répond à
deux craintes possibles, à vérifier avec les équipes : pour les Ops,
perdre le contrôle de la production ; pour les Dev, recevoir des tâches
d'exploitation qu'ils ne maîtrisent pas.

| Étape | Objectif | Actions chez GlossaPro |
|---|---|---|
| Awareness | Comprendre pourquoi changer | Présenter à tous les chiffres du rapport et l'objectif : moins d'attente et d'incidents, pas moins de postes |
| Desire | Avoir envie de participer | Faire choisir aux équipes l'ordre des quick wins ; montrer les premiers gains |
| Knowledge | Savoir comment faire | Plan de formation ci-dessous |
| Ability | Réussir en pratique | Binômes Dev et Ops sur l'application pilote ; droit à l'erreur hors production |
| Reinforcement | Faire durer | Revue mensuelle, réussites partagées, procédures tenues à jour |

Pour les Ops, le contrôle ne disparaît pas : il passe dans des règles
écrites dans le pipeline, qu'ils définissent. Pour les Dev, les tâches
d'exploitation arrivent progressivement, avec un référent Ops dans
l'équipe.

**Plan de formation.**

| Thème | Public | Format | Jalon |
|---|---|---|---|
| Git, merge requests et revue de code | Ops, débutants | Atelier, puis pratique en binôme | J0 |
| Gestion des secrets et failles courantes | Tous | Atelier court | J0 |
| Backup et restore | Équipe plateforme, référents Ops | Exercice de restore chronométré | J0 et J1 |
| Monitoring, alertes et SLO | Ops, développeurs backend | Atelier sur les dashboards de GlossaPro | J1 |
| Tests automatisés et GitLab CI | Développeurs, Integration Team | Pratique sur l'application pilote | J2 |
| Ansible | Équipe plateforme, référents Ops | Pratique sur les scripts existants | J2 |
| Accessibilité numérique | Développeurs frontend, UX designers | Formation, puis audit commenté | J3 |
| OpenTofu et bases du cloud | Équipe plateforme, référents Ops | Formation, puis environnement de test | J4 |

La pratique passe avant la théorie : chaque formation s'appuie sur un
cas réel de GlossaPro et arrive au moment où la compétence sert. Les
supports sont accessibles aux personnes en situation de handicap (titres
structurés, sous-titres des vidéos, textes alternatifs). La formation
représente 93 jours de travail, déjà comptés dans les charges de la
section 4.4.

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
  title Impact et effort des actions
  x-axis Effort faible --> Effort élevé
  y-axis Impact faible --> Impact élevé
  quadrant-1 Challenge
  quadrant-2 Implement
  quadrant-3 Possible
  quadrant-4 Kill
  QW1 Revue unique: [0.15, 0.9]
  QW2 Notifications: [0.3, 0.72]
  QW3 Détection secrets et SAST: [0.25, 0.85]
  QW4 Secrets protégés: [0.35, 0.8]
  QW5 Scripts Ops dans Git: [0.3, 0.55]
  QW6 Test de restore: [0.15, 0.64]
  Pipeline GitLab CI complet: [0.8, 0.9]
  Monitoring centralisé: [0.8, 0.78]
  Backups automatisés: [0.67, 0.72]
  Redondance et LB: [0.8, 0.62]
  Redis vers Valkey: [0.35, 0.3]
```

Les positions sont une estimation qualitative, à revoir avec les
équipes (LB : load balancer). Le diagramme montre les principales
actions ; aucune ne tombe dans *Kill*, car toutes viennent de l'analyse
des besoins et des solutions du rapport.

| N° | Quick win | Impact | Effort | Problèmes et besoins |
|---|---|---|---|---|
| QW1 | Remplacer les cinq approbations par **une revue par un pair et un pipeline vert obligatoire** | Élevé : cible les 24 h d'attente ajoutées en moyenne par les approbations | Faible : décision de la direction et réglage de GitLab | P1, B7 |
| QW2 | Remplacer les messages manuels S07 et S10 par des **notifications automatiques** : en fin de build, l'outil de CI prévient l'équipe suivante ; le changement de statut du ticket Jira la prévient aussi | Élevé : deux transmissions manuelles en moins (4 h de retard au dernier deployment majeur) | Faible : réglage d'outils déjà en place | P1, B1 |
| QW3 | Activer à chaque commit la **détection de secrets** (gitleaks, plus celle de GitLab) et l'**analyse statique** de base de GitLab | Élevé : failles et secrets vus avant la production | Faible : modèles fournis par GitLab, gratuits ; un runner à installer | P2, B3 |
| QW4 | **Sortir les secrets** des scripts et des configurations, les ranger dans le coffre de l'outil qui les utilise (variables protégées de GitLab, identifiants de Jenkins tant qu'il reste en place), puis changer ceux qui ont été exposés | Élevé : risque de fuite réduit | Faible à moyen : inventaire, puis renouvellement | P2, B3 |
| QW5 | Ranger les **scripts des Ops dans un dépôt Git** | Moyen : historique, partage, relecture | Faible | P5, B6 |
| QW6 | Faire un **premier exercice de restore** de la base PostgreSQL sur un serveur de test, et le chronométrer | Élevé : prouve qu'on sait restaurer et mesure le délai réel | Faible : une demi-journée de l'équipe Ops (estimation) | P4, B4 |

Précisions de mise en œuvre :

- **QW1.** Dans l'édition gratuite de GitLab, une approbation n'est pas
  bloquante : il faut l'édition Premium pour imposer un nombre
  d'approbations. La revue unique s'obtient donc avec deux réglages
  gratuits : une main branch protégée, où seuls les Maintainers
  fusionnent, et l'option « Pipelines must succeed », qui refuse la
  fusion tant que le pipeline n'est pas vert. Cette option accepte aussi
  un outil de CI externe : elle fonctionne avec Jenkins en attendant
  GitLab CI. L'édition utilisée par GlossaPro est à confirmer.
- **QW1, limites.** L'édition gratuite n'empêche pas un Maintainer de
  fusionner son propre travail : la relecture par une autre personne est
  une règle d'équipe. Les integration tests manuels (S09) restent en
  place tant qu'ils ne sont pas automatisés. Ce choix suit DORA, qui
  recommande la revue par un pair et des contrôles automatiques plutôt
  que des approbations extérieures à l'équipe
  ([DORA, Streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/)).
- **QW3.** L'analyse statique de GitLab s'exécute dans GitLab CI, sur un
  runner Linux (exécuteur Docker ou Kubernetes), même si Jenkins
  continue de faire les builds
  ([GitLab, SAST](https://docs.gitlab.com/user/application_security/sast/)).
- **QW4 avant QW5.** Les scripts sont analysés par gitleaks **avant**
  leur premier commit : un secret entré dans l'historique de Git y
  reste, même supprimé ensuite.
- **QW6.** Le délai mesuré devient la base de départ du RTO (Recovery
  Time Objective, durée maximale d'arrêt acceptée) ; l'objectif reste
  fixé par la direction.

### 4.2 Actions prioritaires

Les actions plus lourdes (*Challenge*) sont des projets planifiés. Elles
reprennent les priorités du rapport (section 5). L'architecture est résumée
en section 4.3, le calendrier et les ressources en section 4.4 ; le détail
est dans le document technique (sections 2 à 4).

| Priorité | Action | Outils retenus |
|---|---|---|
| 1 | Corriger les 5 failles urgentes, dès le jalon J0 | — |
| 1 | Backups automatisés (en continu pour PostgreSQL), règle 3-2-1 avec copie chiffrée hors ligne et hors site, test de restore régulier | pgBackRest (PostgreSQL), mongodump (MongoDB) |
| 1 | Monitoring et alertes centralisés | Prometheus, Grafana, Loki |
| 2 | Pipeline automatisé du commit à la production, avec tests et contrôles de sécurité ; release en production déclenchée par une personne | GitLab CI, SonarQube, Trivy, gitleaks |
| 2 | Configuration des serveurs décrite dans Git | Ansible |
| 2 | Chemin court et contrôlé pour les hotfixes | GitLab CI |
| 3 | Registries de GitLab à la place d'Artifactory ; arrêt de Jenkins | GitLab |
| 3 | Audit d'accessibilité, puis contrôle à chaque livraison | Audit RGAA, axe-core |
| 3 | Composants critiques doublés et charge répartie ; backup continu de MongoDB | Ansible, load balancer, Percona Backup for MongoDB |
| 4 | Infrastructure pilotée par API, coffre de secrets, mesures d'écoconception, inventaire cryptographique | OpenTofu, OpenBao, RGESN |
| 1 à 4 | Formation des équipes, répartie sur tous les jalons | Plan de la section 3.4 |

### 4.3 Solutions pour le pipeline et l'automatisation

Les outils ont été comparés dans le rapport d'analyse (section 4), avec
une grille pondérée et des critères éliminatoires. En résumé :

- **GitLab CI** porte le pipeline : GitLab est déjà le dépôt de code, et
  ses registries remplacent aussi Artifactory : deux outils de moins.
- **Les contrôles de sécurité** sont automatiques. À chaque merge
  request : gitleaks (secrets) et Trivy (dépendances). Après la fusion et
  avant tout deployment : SonarQube (analyse du code), dont l'édition
  gratuite n'analyse que la main branch. L'image de Trivy est épinglée
  par digest, pour toujours exécuter la version vérifiée.
- **Ansible**, déjà présent, décrit la configuration des serveurs dans
  Git ; OpenTofu viendra ensuite pour créer l'infrastructure par API.
- **Licences.** Les outils ajoutés sont open source et maintenus. Pour
  GitLab, cela dépend de l'édition : la Community Edition est open
  source (MIT), l'Enterprise Edition contient des parties
  propriétaires. Les fonctions retenues ici existent dans l'offre
  gratuite. Le coût principal est le temps de prise en main, prévu dans
  le plan de formation.

**L'architecture en un coup d'œil.** Ce schéma simplifié montre le SI visé à
la fin de J3 ; le schéma complet est dans le document technique
(section 2.4).

```mermaid
flowchart TB
  DEV["Équipes produit<br/>écrivent le code"]
  GIT["GitLab<br/>construit, teste et contrôle"]
  STG["Intégration<br/>répétition avant la production"]
  U(["Clients et utilisateurs"])
  subgraph PROD["Production"]
    GW["API gateway<br/>deux exemplaires"]
    APP["GlossaFlow et GlossaLearn<br/>services doublés"]
    DB[("Bases de données<br/>copies à jour")]
  end
  MON["Monitoring<br/>mesure et alerte les équipes"]
  BAK[("Backups<br/>dont une copie hors ligne")]
  DEV -- "1 · changement" --> GIT
  GIT -- "2 · installation automatique" --> STG
  STG -- "3 · release déclenchée<br/>par une personne" --> APP
  U --> PROD
  GW --> APP
  APP --> DB
  APP -- "métriques et logs" --> MON
  DB -- "backups" --> BAK
  classDef default fill:#ffffff,stroke:#374151,color:#1f2937
  classDef nouveau fill:#dcfce7,stroke:#166534,stroke-width:2px,color:#1f2937
  class STG,MON,BAK nouveau
  style PROD fill:#f9fafb,stroke:#6b7280,color:#1f2937
```

**Légende.** Fond vert, cadre vert épais : élément nouveau, ou absent de
l'inventaire actuel. Fond blanc : élément existant ; « deux exemplaires »,
« doublés » et « copies » signalent ce qui s'y ajoute.

**Description du schéma.** Une équipe produit propose un changement dans
GitLab, qui le construit, le teste et le contrôle. La version est d'abord
installée en intégration. Si tout va bien, une personne déclenche la
release en production. Les utilisateurs entrent par l'API gateway, qui
répartit les demandes entre les exemplaires de chaque service. La
production envoie ses métriques au monitoring, qui alerte les équipes, et
ses données vers les backups.

| Composant | À quoi il sert | Aujourd'hui | À la fin de J3 |
|---|---|---|---|
| API gateway | Entrée unique des utilisateurs | Un exemplaire | Deux exemplaires |
| Services de GlossaFlow et de GlossaLearn | Faire fonctionner les applications | Un exemplaire chacun | Deux exemplaires, sur deux serveurs physiques |
| Bases de données | Garder les données des clients | Un exemplaire chacune ; aucun backup décrit | Copies tenues à jour et backups testés |
| GitLab | Ranger le code, construire, tester, contrôler | Code seulement ; Jenkins et Artifactory à côté | Code, pipeline et paquets au même endroit |
| Ansible | Installer et configurer les serveurs | Présent, sans lien décrit avec les serveurs | Lancé par le pipeline, seul chemin vers la production |
| Intégration | Vérifier une version avant les clients | Utilisée, mais absente de l'inventaire | Configurée comme la production |
| Monitoring | Voir une panne avant les clients | « Limité », sans dashboard centralisé | Métriques, logs et alertes centralisés |
| Backups | Retrouver les données après un incident | Aucun décrit | Automatiques, dont une copie hors ligne |

Un pipeline de démonstration sur GitHub Actions, avec les mêmes
contrôles, accompagnera cette proposition ; son README expliquera
comment le transposer dans GitLab CI.

### 4.4 Approche itérative : jalons et cycles de feedback

La transformation avance par jalons. Chacun a un critère de sortie
vérifiable : on ne passe au suivant que lorsqu'il est atteint.

| Jalon | Contenu | Critère de sortie |
|---|---|---|
| J0 · Quick wins et urgences | Correction des 5 failles urgentes ; QW1 à QW6 ; référents Ops, référent sécurité et suppléants nommés ; première mesure des métriques DORA | Les 5 failles sont corrigées ; les 6 quick wins sont en place ; les référents sont nommés ; les valeurs de départ sont connues |
| J1 · Protéger | Autres actions de priorité 1 | Aucun secret détecté dans les dépôts ; backups conformes au RPO fixé par la direction et restore testé, pour PostgreSQL et MongoDB ; une copie hors ligne gardée sur un autre site ; alertes centralisées |
| J2 · Accélérer | Actions de priorité 2, d'abord sur l'application pilote (interface de GlossaLearn), puis sur GlossaFlow, enfin sur les services de GlossaLearn | Deployment en intégration sans intervention manuelle ; release en production automatisée, déclenchée par une personne ; tests et contrôles de sécurité bloquants |
| J3 · Regrouper et fiabiliser | Actions de priorité 3 | Jenkins et Artifactory arrêtés ; audit RGAA fait ; composants critiques doublés ; MongoDB restauré à un instant précis lors d'un test |
| J4 · Transformer | Actions de priorité 4 | Infrastructure décrite en code ; secrets dans un coffre centralisé |

**Calendrier et ressources.** Le mois 1 commence quand la direction valide
la proposition. Une journée (j) est le travail d'une personne pendant un
jour.

| Jalon | Mois | Charge estimée | À réunir avant de commencer |
|---|---|---|---|
| J0 | 1 | 56 j | Accord de la direction, référents nommés |
| J1 | 2 et 3 | 88 j | RTO et RPO fixés, capacité des serveurs connue, matériel de backup |
| J2 | 4 à 7 | 217 j | Un restore réussi |
| J3 | 8 à 10 | 119 j | Toutes les applications dans GitLab CI, serveurs assez puissants |
| J4 | 11 et 12 | 66 j | Serveurs décrits dans Ansible |
| **Total** | **12 mois** | **546 j** | |

- **Temps réservé.** L'équipe plateforme y consacre la moitié de son temps,
  les référents Ops 40 % et les équipes produit 10 %. La production des
  équipes continue. La charge représente 61 % de ce temps réservé ; le
  reste couvre les imprévus. Le temps de pilotage (Expert DevOps et Diego)
  s'ajoute à ce total.
- **Précision.** C'est un ordre de grandeur : le besoin réel peut aller de
  410 à 955 j environ. Dans le cas le plus défavorable, J4 est reporté ;
  ce qui protège et accélère passe d'abord.
- **Achats à faire chiffrer.** Indispensable : le matériel de backup. Selon
  la capacité actuelle : un serveur de plus. En option : formations
  externes, audit RGAA par un prestataire, GitLab Premium. Aucun montant
  n'est avancé sans devis.

Le calendrier détaillé, les responsables par étape et les références de ces
valeurs sont dans le document technique (section 4 et annexes A et B).

**Application pilote.** L'interface de GlossaLearn (GSL-FRONT-001) passe
la première dans le nouveau pipeline. Elle n'a pas de base de données, ce
qui simplifie le retour arrière, et son équipe compte un expert. Une
panne la rendrait toutefois inaccessible aux utilisateurs : l'ancienne
chaîne reste donc disponible jusqu'à la validation de la nouvelle.

**GlossaFlow juste après.** Ses trois applications migrent en deuxième, car
c'est là que les délais de deployment pèsent le plus. Elles ne passent pas
en premier : l'équipe n'a pas d'expert et ses connaissances DevOps sont
« faibles » (schéma organisationnel, page 3) ; le pilote permet de régler
les premières difficultés avant son tour. GlossaFlow en profite pourtant
dès J0, car la revue unique (QW1) réduit l'attente des approbations. Les
deux services de GlossaLearn suivent.

**Backups et RPO.** Le RPO (Recovery Point Objective) est la quantité de
données qu'on accepte de perdre. Un backup quotidien seul peut perdre
jusqu'à 24 h de données. La proposition est donc de sauvegarder en
continu : entre deux backups complets, on archive le journal des
modifications de la base, puis on le rejoue jusqu'à l'instant voulu
(Point-In-Time Recovery, PITR). Détails et sources : rapport,
section 4.4.

| Base | À partir de J1 | À partir de J3 |
|---|---|---|
| PostgreSQL (GlossaFlow) | pgBackRest, journal archivé au moins chaque minute en cas d'activité : perte visée d'environ une minute au maximum | Inchangé |
| MongoDB (GlossaLearn) | mongodump : perte possible égale à l'intervalle entre deux copies | Percona Backup for MongoDB, une fois la réplication activée : journal archivé toutes les 10 minutes par défaut, réglable |

Ces valeurs sont une proposition de RPO, à valider par la direction. Si
l'archivage échoue, le journal s'accumule sur le disque du serveur : le
monitoring doit donc alerter sur chaque échec.

**Règle 3-2-1.** Les backups suivent la règle conseillée par la
[CNIL](https://www.cnil.fr/fr/securite-sauvegarder-et-prevoir-la-continuite-dactivite) :
3 copies des données, sur 2 supports différents, dont 1 hors ligne. La
copie hors ligne, débranchée du réseau, reste hors d'atteinte d'un
ransomware ; elle est chiffrée et gardée sur un autre site.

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
- **Artifactory.** Jenkins continue d'y publier les applications qui
  n'ont pas encore migré. Après la dernière migration, il passe en
  lecture seule, pour les versions déjà publiées, puis il est arrêté.
- **Jira** est gardé pour les tickets ; il est relié à GitLab pour
  suivre un changement du ticket jusqu'à la production.
- **Ansible** reprend les scripts existants des Ops, à partir du dépôt
  Git créé en QW5.
- **Monitoring.** Si GlossaPro utilise déjà Zabbix pour les serveurs, il
  peut être gardé ; Prometheus prend en charge les applications et les
  SLO.
- **Bases de données.** PostgreSQL et MongoDB sont gardées. Tout
  regrouper sur PostgreSQL est une évolution à étudier plus tard : une
  seule base à maintenir, mais du code de GlossaLearn à modifier et des
  données à migrer (rapport, section 4.8).

### 4.6 Effets sur la performance et la disponibilité

Chaque solution répond à un problème relevé dans le rapport annuel. Les
effets sont des objectifs, vérifiés par les métriques de la section 5.2.

| Problème constaté | Solution | Effet attendu | Jalon |
|---|---|---|---|
| Panne ou attaque découverte après une heure | Monitoring et alertes centralisés | Équipe prévenue en quelques minutes | J1 |
| Incident résolu en 4 h en moyenne | Alertes, procédures écrites, on-call ; retour automatisé à la version précédente en J2 | 1 h | J1 à J3 |
| Données perdues après un incident matériel | Backups continus et restore testé | Environ une minute de données au maximum pour PostgreSQL | J1 |
| Deployments de GlossaFlow en 8 h, avec un impact sur la disponibilité | Pipeline automatisé, tests bloquants | 2 h, et moins d'erreurs en production | J2 |
| GlossaLearn disponible à 85 % pendant une campagne | API gateway et services doublés, base MongoDB en trois copies | 99,5 % sur 30 jours, soit 3 h 36 d'arrêt au plus | J3 |
| GlossaLearn répond en 30 s pendant un pic | Charge partagée entre deux exemplaires ; load test avant chaque campagne | 5 s au plus | J3 |
| Attaque DDoS : 1 h d'interruption | Alerte sur le trafic, nombre de requêtes limité par adresse, filtrage par l'opérateur Internet ou l'hébergeur | Interruption plus courte ; aucune protection n'est totale | J1 |
| GlossaFlow traite un document en 15 min pour 5 visées | Mesure du temps de chaque étape | Cause identifiée ; aucun gain promis à ce stade | J1 |

**Avant une campagne.** Un load test simule l'affluence attendue. Il vérifie
aussi qu'un exemplaire tient la charge seul, au cas où l'autre tomberait
en panne. Sinon, un exemplaire est ajouté avec Ansible, si les serveurs le
permettent.

**Deux limites à connaître.**

- **Pas de scalabilité automatique la première année.** Les services
  fonctionnent sur des machines virtuelles : ajouter un exemplaire reste
  une action préparée par une personne. Kubernetes saurait le faire seul ;
  c'est une évolution, après la montée en compétences.
- **Un exemplaire de secours, pas deux.** Google conseille d'en prévoir deux
  de plus que le nécessaire
  ([SRE Book](https://sre.google/sre-book/service-best-practices/)). Avec
  4 serveurs physiques, un seul est plus réaliste pour commencer.

La protection contre les attaques DDoS suit le
[guide de l'ANSSI](https://www.cybermalveillance.gouv.fr/medias/2019/11/NP_Guide_DDoS.pdf) :
les équipements d'une entreprise ne suffisent pas face à une grosse
attaque, il faut aussi l'aide de l'opérateur.

## 5. Critères d'évaluation et bonnes pratiques

<!-- Consigne du modèle : critères d'évaluation et d'acceptation des
nouvelles solutions DevOps ; métriques de suivi de la performance des
processus ; bonnes pratiques en sécurité, accessibilité numérique et impact
écologique ; processus de revue et d'amélioration continue. -->

### 5.1 Critères d'évaluation et d'acceptation

Une seule grille sert pendant toute la transformation, pour que les choix
restent comparables :

| Question | Critère utilisé | Référence |
|---|---|---|
| Quel outil choisir ? | Matrice pondérée sur 60 points : réponse au besoin, intégration avec l'existant, prise en main, coût et licence, sécurité et maintenance. La confidentialité du code et des données est éliminatoire. | Rapport, section 4.1 |
| Le jalon est-il terminé ? | Critères de sortie, tous atteints et vérifiés | Section 4.4 |
| La transformation fonctionne-t-elle ? | Métriques DORA, SLO et objectifs du rapport annuel | Section 5.2 |

Une nouvelle solution est **acceptée** pour toutes les équipes lorsque :

- elle a fonctionné sur l'application pilote ;
- elle est surveillée, et une alerte signale sa panne ;
- au moins deux personnes savent l'utiliser et la dépanner ;
- sa procédure est écrite et a été suivie par une autre personne que son
  auteur ;
- un retour à l'ancienne solution reste possible jusqu'à cette
  validation.

### 5.2 Métriques de suivi

Les valeurs et leurs sources sont détaillées dans le rapport
(section 3.3). Les cibles marquées d'un astérisque sont des propositions
à valider par la direction.

| Métrique | Aujourd'hui | Cible | Qui la suit |
|---|---|---|---|
| Deployment frequency (DORA) | Non documentée | Au moins une fois par semaine * | Équipes produit |
| Change lead time (DORA) | Environ 34 h 30 en moyenne, à partir de la préparation de la release | Moins d'un jour * | Équipes produit |
| Change fail rate (DORA) | Non mesurée | Valeur de départ à établir, puis à réduire | Équipes produit |
| Failed deployment recovery time (DORA) | Non mesurée séparément | 1 h | Équipes produit et plateforme |
| Deployment rework rate (DORA) | Non mesurée | Valeur de départ à établir | Équipes produit |
| Délai d'approbation d'un deployment | 24 h en moyenne | À fixer avec la direction en J0 | Diego |
| Durée d'un deployment | 8 h | 2 h | Équipe plateforme |
| Tests automatisés | 40 % | 80 % | Équipes produit |
| Détection d'un incident | 1 h | Quelques minutes, par une alerte automatique * | Équipe plateforme |
| Résolution d'un incident | 4 h en moyenne | 1 h | Ops et équipes produit |
| Perte de données maximale (RPO) | 3 % des transactions des dernières 24 h perdues lors d'un incident | Environ 1 minute pour PostgreSQL * ; à fixer pour MongoDB | Équipe plateforme |
| Disponibilité de GlossaLearn (SLO) | 85 % pendant une campagne | 99,5 % sur 30 jours | Équipe GlossaLearn |
| Temps de réponse de GlossaLearn (SLO) | 30 s pendant un pic | 5 s au plus | Équipe GlossaLearn |
| Traitement d'un document par GlossaFlow (SLO) | 15 min | 5 min au plus | Équipe GlossaFlow |

Deux règles évitent les mauvais usages :

- la vitesse et la stabilité se lisent **ensemble** : livrer plus souvent
  n'est un progrès que si les incidents n'augmentent pas ;
- les métriques servent à améliorer le système, **jamais à noter une
  personne** ou à classer les équipes.

### 5.3 Bonnes pratiques

| Domaine | Pratiques retenues | Vérification |
|---|---|---|
| Sécurité | Contrôles à chaque changement (gitleaks, SonarQube, Trivy) ; secrets hors du code ; droits limités au nécessaire ; backups selon la règle 3-2-1 | Pipeline bloqué si une faille critique ou un secret est trouvé ; restore testé |
| Accessibilité numérique | Audit RGAA des deux applications ; accessibilité dans les critères d'acceptation ; déclaration d'accessibilité et moyen de signaler un problème ; outils internes et documents accessibles aussi | axe-core à chaque livraison ; audit manuel et tests avec un lecteur d'écran, car un outil automatique ne trouve pas tous les défauts |
| Impact écologique | Mesurer d'abord ; serveurs dimensionnés au plus juste ; environnements de test arrêtés hors des heures de travail ; cache de la CI ; artifacts anciens supprimés | Consommation des serveurs et durée des pipelines suivies dans Grafana |

Le détail et les références (RGAA, RGESN, RGPD, ANSSI) sont dans le
rapport, sections 2.4 et 3.4.

### 5.4 Revue et amélioration continue

| Fréquence | Revue | Question posée |
|---|---|---|
| Chaque mois | Métriques DORA et SLO | Livre-t-on plus vite sans perdre en stabilité ? |
| À chaque incident majeur | Post-mortem | Qu'est-ce qui a permis l'incident, et que change-t-on ? |
| À la fin de chaque jalon | Rétrospective et critères de sortie | Peut-on passer au jalon suivant ? |
| Chaque trimestre | Restore depuis la copie hors ligne ; versions et fins de support des outils | Sait-on encore restaurer ? Un outil est-il à remplacer ? |
| Chaque année | Grille des outils, objectifs, obligations légales | Les choix sont-ils encore adaptés à l'entreprise ? |

Chaque action décidée a un responsable et une date, et elle est suivie
dans Jira. Une action non faite est rediscutée à la revue
suivante : elle est gardée, modifiée ou abandonnée.

## 6. Conclusion

<!-- Consigne du modèle : points clés et bénéfices attendus ; prochaines
étapes, responsabilités et conditions de succès de la transformation. À
rédiger en dernier. -->

**Points clés.**

- **Une organisation plus simple.** Deux équipes produit livrent et
  suivent leur application ; une équipe plateforme leur fournit les
  outils. Chaque tâche critique est maîtrisée par au moins deux
  personnes.
- **Moins d'outils.** GitLab remplace progressivement Jenkins et
  Artifactory.
- **Une avancée par étapes.** Chaque jalon a des critères de sortie
  vérifiables.
- **Des décisions appuyées sur des mesures.** Les métriques sont relues
  chaque mois, sans servir à juger les personnes.

**Bénéfices attendus.** Ce sont des objectifs à mesurer, pas des
résultats garantis :

| Pour qui | Aujourd'hui | Objectif |
|---|---|---|
| Clients | GlossaLearn disponible à 85 % pendant une campagne | 99,5 % sur 30 jours |
| Clients | Incident résolu en 4 h en moyenne | 1 h |
| Équipes | Deployment en 8 h, largement manuel | 2 h, automatisé |
| Équipes | 40 % des tests automatisés | 80 % |
| Direction | 3 % des transactions des dernières 24 h perdues lors d'un incident | Environ une minute de données au maximum pour PostgreSQL |

**Prochaines étapes.**

| Étape | Responsable |
|---|---|
| Valider cette proposition et les décisions ci-dessous | Maryam Karim |
| Présenter la démarche aux équipes et recueillir leurs craintes | Expert DevOps, avec Diego |
| Nommer les référents Ops, le référent sécurité et les suppléants | Diego |
| Corriger les 5 failles urgentes | Équipes produit, avec l'équipe plateforme |
| Lancer les quick wins et mesurer les valeurs de départ | Toutes les équipes, coordonnées par l'Expert DevOps |

**Décisions attendues de la direction.**

1. Remplacer les cinq approbations par une revue selon le risque.
2. Fixer le RTO, le RPO de chaque base et la fréquence de la copie hors
   ligne.
3. Choisir les horaires de l'on-call : heures ouvrées, ou astreinte plus
   large.
4. Former un développeur ou recruter pour les services Python.
5. Nommer un Product Owner par produit.
6. Faire chiffrer le matériel de backup et confirmer le temps réservé à
   chaque équipe (section 4.4).
7. Confirmer les points inconnus : capacité des serveurs, édition de
   GitLab, outil de monitoring actuel, messagerie, protection anti-DDoS
   de l'opérateur Internet ou de l'hébergeur.

**Conditions de succès.**

- La direction soutient la démarche et protège du temps pour la
  formation et les quick wins.
- Les équipes participent aux choix, et leurs craintes sont entendues.
- Un jalon n'est pas déclaré terminé tant que ses critères ne sont pas
  atteints.
- La charge de l'équipe plateforme est surveillée : mieux vaut décaler
  une action que tout mener en même temps.

## Annexes

<!-- Consigne du modèle : diagrammes organisationnels, plans de formation,
exemples de chartes d'équipe, études de cas. -->

L'organigramme cible est en section 3.1 et le plan de formation en
section 3.4.

### Annexe A. Exemple de charte d'équipe

Cette charte est un point de départ : chaque équipe produit l'adapte et
la valide lors de sa première rétrospective.

1. **Nous livrons ensemble.** Une fonctionnalité est terminée quand elle
   fonctionne en production, pas quand le code est écrit.
2. **Tout changement passe par Git** et par une merge request relue par
   une autre personne.
3. **Un pipeline rouge est prioritaire.** On le répare avant d'ajouter
   du nouveau code.
4. **Aucun secret dans le code.** Un secret publié par erreur est
   signalé tout de suite et remplacé.
5. **Nous parlons des erreurs sans chercher de coupable.**
6. **Nous partageons ce que nous savons.** Une tâche critique n'est
   jamais connue d'une seule personne.
7. **Nous pensons à tous les utilisateurs.** L'accessibilité se vérifie
   à chaque livraison.

### Annexe B. Étude de cas : un deployment difficile, avant et après

Le rapport annuel cite plusieurs difficultés lors de deployments récents
(pages 3, 6 et 9). Elles sont réunies ici pour illustrer les changements
proposés ; le rapport ne précise pas s'il s'agit toujours du même
deployment.

| Ce qui s'est passé | Ce qui change | Jalon |
|---|---|---|
| Erreurs de communication entre équipes : 4 h de retard | Notifications automatiques, puis pipeline sans transmission manuelle | J0, puis J2 |
| 15 % des builds en erreur, à cause de l'intégration entre GitLab et Jenkins | Build dans GitLab CI : plus de synchronisation entre deux outils | J2 |
| 10 bugs critiques découverts en production | Tests automatisés à chaque changement, bloquants en cas d'échec | J2 |
| 12 h de délai, avec un impact sur la disponibilité | Release automatisée, déclenchée par une personne, avec un retour arrière préparé pour les changements à risque | J2 |
| 24 h d'attente en moyenne pour les approbations | Une revue selon le risque et un pipeline vert | J0 |

Limite : ces changements réduisent les causes connues, mais ne
garantissent pas l'absence d'incident. Le post-mortem sert justement à
traiter les causes qui n'avaient pas été prévues.

### Annexe C. Glossaire

| Terme | Définition simple |
|---|---|
| Artifact | Fichier produit par un build, prêt à être installé |
| Build | Transformation du code en application exécutable |
| CI/CD | Continuous Integration / Continuous Delivery : construire, tester et préparer la livraison automatiquement à chaque changement |
| Deployment | Installation d'une version dans un environnement |
| DDoS | Distributed Denial of Service : attaque qui sature un service sous un grand nombre de demandes |
| DORA | DevOps Research and Assessment : programme de recherche qui a défini cinq métriques de livraison |
| Hotfix | Correction urgente d'un problème en production |
| IaC | Infrastructure as Code : serveurs et configuration décrits dans des fichiers |
| Load test | Simulation d'une forte affluence, pour connaître la limite d'un service |
| Maintainer | Rôle GitLab qui autorise notamment à fusionner dans une branch protégée |
| Merge request | Demande de fusion d'un changement, relue avant d'être acceptée |
| On-call | Personne joignable pour traiter un incident |
| Pipeline | Suite d'étapes automatiques, du code à la livraison ; « vert » s'il a réussi, « rouge » s'il a échoué |
| Post-mortem | Analyse écrite d'un incident, pour éviter qu'il se reproduise |
| Quick win | Action utile, rapide et peu coûteuse |
| Registry | Espace de stockage des artifacts ou des images de containers |
| Release | Mise à disposition d'une nouvelle version aux utilisateurs |
| RGAA | Référentiel général d'amélioration de l'accessibilité |
| RGESN | Référentiel général d'écoconception de services numériques |
| RPO | Recovery Point Objective : quantité de données qu'on accepte de perdre |
| RTO | Recovery Time Objective : durée d'interruption maximale acceptée |
| Runner | Machine qui exécute les étapes du pipeline |
| SAST | Static Application Security Testing : recherche de failles dans le code, sans l'exécuter |
| SLO | Service Level Objective : niveau de service visé, par exemple 99,5 % de disponibilité |
