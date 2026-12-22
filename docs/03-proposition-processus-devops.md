# Proposition de processus DevOps

Transformation DevOps de GlossaPro · Option B · Décembre 2026

## Synthèse pour la direction

**Ce que nous proposons.** Livrer plus vite et plus sûrement, sans tout changer
d'un coup. La transformation s'appuie sur GitLab, déjà en place, rapproche les
équipes Dev et Ops et avance par cinq jalons, de J0 à J4 : d'abord protéger,
ensuite accélérer, enfin transformer. Aucun poste n'est supprimé.

**Ce que GlossaPro vise.**

| Pour qui | Aujourd'hui | Objectif |
|---|---|---|
| Clients | GlossaLearn disponible à 85 % pendant une campagne | 99,5 % sur 30 jours |
| Clients | Incident résolu en 4 h en moyenne | 1 h |
| Équipes | Déploiement en 8 h, largement manuel | 2 h, automatisé |
| Équipes | 40 % des tests automatisés | 80 % |
| Direction | 3 % des transactions des dernières 24 h perdues lors d'un incident | Environ une minute de données au maximum pour PostgreSQL |

Ce sont des objectifs à mesurer, pas des résultats garantis.

**Ce que cela demande.** Environ 12 mois de calendrier et 546 journées de
travail. Ces journées s'additionnent entre 19 personnes, qui y consacrent
chacune une partie de leur temps : la production des équipes continue. C'est un
ordre de grandeur, à affiner à la fin de chaque jalon (section 4.4).

**Le premier risque est humain.** Trop de savoir repose sur quelques personnes,
et un changement imposé est souvent mal suivi. Les rôles sont donc proposés
avant d'être confirmés, chaque rôle critique a un suppléant qui sait le tenir
seul, chaque équipe garde un jour sur cinq libre pour les imprévus, et le
calendrier tient compte des absences (sections 3 et 4.4). Les situations
prévisibles, comme une absence, une réticence, un budget refusé ou une panne
des locaux, ont une réponse écrite d'avance (annexe G).

**Ce que la direction doit décider.** Sept points, dont le remplacement des
cinq approbations et la perte de données acceptée (section 6).

## 1. Introduction

**Contexte.** GlossaPro édite GlossaFlow (traduction automatique) et
GlossaLearn (apprentissage des langues). L'entreprise grandit vite, et sa façon
de livrer n'a pas suivi. Le [rapport d'analyse](01-rapport-analyse.md) en donne
les conséquences :

- un déploiement prend 8 h au lieu des 2 h visées, et attend 24 h en moyenne
  l'approbation de cinq personnes ;
- 60 % des tests restent manuels, et 10 bugs critiques ont été trouvés en
  production après le dernier déploiement ;
- la dernière analyse de sécurité a révélé 15 failles critiques, dont 5
  urgentes ;
- deux incidents ont été détectés après une heure, un incident est résolu en
  4 h en moyenne, et des données ont déjà été perdues.

**Pourquoi une transformation DevOps ?** Ces difficultés ont une cause
commune : Dev et Ops travaillent séparément et se transmettent le travail à la
main. Ajouter un outil ne suffirait pas. Il faut changer ensemble
l'organisation, les processus et les outils.

**Objectifs de ce document.**

1. Proposer une organisation où Dev et Ops partagent la responsabilité de la
   production.
2. Définir les actions, leur ordre et les critères pour passer d'une étape à la
   suivante.
3. Donner à la direction les éléments pour décider et suivre les progrès.

**À qui s'adresse-t-il ?** À la direction et aux responsables d'équipes.

| Pour savoir | Lire |
|---|---|
| Où va GlossaPro et pourquoi | Section 2 |
| Ce qui change pour les équipes | Section 3 |
| Par quoi commencer et dans quel ordre | Section 4 |
| Comment mesurer les progrès | Section 5 |
| Ce que la direction doit décider | Section 6 |

Le rapport d'analyse contient les constats détaillés et les comparaisons
d'outils ; le [document technique](02-document-technique.md), l'architecture et
le plan de mise en œuvre. Un glossaire est en annexe C.

## 2. Diagnostic et orientations stratégiques

**Rappel du diagnostic.** Les technologies de GlossaPro sont actuelles et
maintenues ; c'est la façon de livrer qui freine l'entreprise. Le rapport pose
cinq problématiques (section 3.2) :

| N° | Problématique | Chiffre clé |
|---|---|---|
| P1 | Livrer plus vite, sans transmissions manuelles | Déploiement en 8 h pour 2 h visées ; 24 h d'approbation |
| P2 | Trouver défauts et failles avant la production | 40 % de tests automatisés ; 15 failles critiques |
| P3 | Tenir les performances promises pendant les pics | GlossaLearn à 85 % de disponibilité pour 99,5 % visés |
| P4 | Détecter vite un incident et rétablir en moins d'une heure | Deux incidents détectés après 1 h ; résolution en 4 h en moyenne |
| P5 | Faire travailler Dev et Ops avec les mêmes outils | Scripts des Ops hors de Git ; 43 % du temps mesuré sur la chaîne porté par deux personnes |

**Orientations retenues**, dans cet ordre :

1. **Protéger d'abord** : sécurité, backups testés et monitoring. Ces actions
   réduisent les risques les plus graves et ne dépendent pas du reste.
2. **Accélérer ensuite** : un pipeline automatisé du commit à la production,
   avec tests et contrôles de sécurité, et une revue proportionnée au risque à
   la place des cinq approbations.
3. **Transformer enfin** : regrouper les outils, doubler les composants
   critiques, puis piloter l'infrastructure par API et préparer le cloud.

**Justification.** GlossaPro est une entreprise en croissance, dont 60 % des
équipes ne maîtrisent pas pleinement les outils cloud et dont six personnes sur
dix-neuf débutent. Une transformation par étapes, avec des résultats visibles
dès les premières semaines, est plus facile à adopter qu'un changement d'outils
et d'organisation en une seule fois. La formation accompagne chaque étape, au
moment où la compétence sert (section 3.4).

Ces orientations couvrent les cinq dimensions d'une démarche DevOps, et pas
seulement l'outillage : le contrôle est en annexe E.

**Périmètre de la transformation.**

- **Inclus** : la chaîne de livraison des deux produits, l'organisation des
  équipes Dev et Ops, la sécurité, les backups, le monitoring, la gestion des
  secrets et de la configuration, l'accessibilité et l'impact écologique.
- **Hors périmètre** : le code des applications et leurs performances de
  traitement ; la migration complète vers le cloud et Kubernetes, qui demandent
  d'abord une montée en compétences ; le meilleur niveau de DORA dès la
  première année.

## 3. Nouvelle structure organisationnelle

### 3.1 Structure proposée

La structure s'inspire de
[Team Topologies](https://teamtopologies.com/key-concepts), une méthode qui
distingue les équipes selon leur mission. Elle est allégée pour les
19 personnes des équipes techniques : ce sont les missions qui évoluent.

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

**Description du schéma.** Trait plein : lien hiérarchique. Les trois équipes et
l'Expert DevOps dépendent de Diego, rattaché à Maryam Karim. Trait pointillé :
les équipes produit utilisent, en libre-service, le pipeline et les outils
fournis par l'équipe plateforme. L'Expert DevOps accompagne les équipes sans les
diriger.

| Équipe | Aujourd'hui | Demain | Mission |
|---|---|---|---|
| GlossaLearn (équipe produit) | 9 Dev et UX | Les mêmes, plus 1 référent Ops | Développer, livrer et suivre son produit en production |
| GlossaFlow (équipe produit) | 5 Dev et UX | Les mêmes, plus 1 référent Ops | Développer, livrer et suivre son produit en production |
| Équipe plateforme | Integration Team (2) et Mathieu | 3 personnes | Fournir le pipeline, les backups, le monitoring et la configuration des serveurs en libre-service |

Les deux référents Ops seraient les deux autres membres de la Production Team.
Ils rejoignent les équipes produit au quotidien, gardent un lien fort avec
l'équipe plateforme et se remplacent l'un l'autre.

**Une organisation proposée, pas imposée.** Ce schéma est un point de départ :

1. chaque personne en parle en entretien avant toute annonce ;
2. les rôles de référent et de suppléant sont ouverts d'abord aux volontaires ;
3. Diego arbitre et confirme, avec les ressources humaines si un poste change.
   Le comité social et économique est consulté quand la loi le prévoit
   ([Code du travail, L2312-8](https://code.travail.gouv.fr/code-du-travail/l2312-8)).

**L'Expert DevOps.** Ce poste, récent, s'ajoute aux 19 personnes du schéma
organisationnel. Il porte la feuille de route, forme et soutient les équipes, et
suit les indicateurs. L'équipe plateforme reprend entièrement la feuille de route
à la fin de J4.

**Pourquoi pas une « équipe DevOps » à part ?** Elle ajouterait un troisième silo
entre Dev et Ops, donc un passage de relais de plus.
[DevOps Topologies](https://web.devopstopologies.com/) classe ce modèle parmi
les organisations à éviter.

**Et une équipe SRE ?** Le SRE (*Site Reliability Engineering*) confie la
fiabilité de la production à des ingénieurs qui automatisent l'exploitation
([Google, SRE Book](https://sre.google/sre-book/introduction/)). Une équipe
SRE dédiée ne se justifie pas avec cinq Ops : une rotation d'on-call jour et
nuit demande déjà au moins huit personnes (section 3.3). Ses pratiques sont
reprises sans créer de poste : objectifs de service (SLO, section 5.2),
post-mortem et on-call (section 3.3), et la moitié du temps de l'équipe
plateforme réservée à l'automatisation, comme le conseille Google (document
technique, annexe B).

**Deux personnes au moins, trois pour la production.** Chaque tâche critique est
maîtrisée par au moins deux personnes à la fin de J2. Pour les tâches dont
dépend la production (release et rollback, restore, gestion des secrets,
maintenance du pipeline, réponse aux alertes), il en faut trois à la fin de J4 :
avec deux personnes, une absence pendant les congés de l'autre laisse la tâche
sans personne. C'est une règle de prudence, pas une norme (document technique,
annexe B). Chaque procédure critique est écrite, puis testée par une personne
qui ne l'a pas rédigée. Chaque rôle critique a un suppléant :

| Rôle critique | Qui le tient aujourd'hui | Suppléant proposé |
|---|---|---|
| Pilotage de la transformation | Expert DevOps | Un volontaire de l'équipe plateforme |
| Serveurs, backups et restore | Mathieu, seul expert Ops | Un volontaire de l'Integration Team |
| Suivi de la production, par produit | Production Team | Les deux référents Ops se remplacent |
| Sécurité | Personne | Un référent et un suppléant dans l'équipe plateforme |
| Backend de GlossaLearn | Ahmed, seul expert Dev | Un développeur backend confirmé de l'équipe |
| Backend et frontend de GlossaFlow | Une seule personne confirmée par spécialité | Un débutant volontaire, en binôme |
| Services Python | Personne | Former un volontaire ou recruter |

Une même personne ne cumule pas plus de deux de ces rôles.

**Un suppléant qui peut vraiment remplacer.** Le but n'est pas de rendre chacun
interchangeable : dans un métier technique, apprendre une autre spécialité prend
plusieurs mois. Le but est qu'aucune tâche critique ne dépende d'une seule
personne ([OpenClassrooms](https://openclassrooms.com/fr/courses/7906236-ameliorez-l-efficacite-de-votre-equipe/8043824-deployez-une-matrice-de-competences)).

- **Un niveau mesuré.** Chaque compétence se note de 0 à 3 : 0, aucune
  connaissance ; 1, fait avec de l'aide ; 2, fait seul ; 3, sait former
  ([OpenClassrooms](https://openclassrooms.com/fr/courses/7906236-ameliorez-l-efficacite-de-votre-equipe/8043531-definissez-le-niveau-actuel-des-competences)).
  Un suppléant compte à partir du niveau 2. Pour GlossaFlow, il vise d'abord les
  tâches courantes : déployer, restaurer, lire une alerte.
- **La rotation.** Le titulaire et son suppléant font à tour de rôle les tâches
  rares : test de restore, changement des secrets, mise à jour du pipeline et des
  serveurs. Une tâche faite une fois par an s'oublie.
- **Un vrai test pendant les congés d'été.** En principe, chacun prend une fois
  par an au moins 12 jours ouvrables de suite, dans une période qui comprend mai
  à octobre ([L3141-19](https://code.travail.gouv.fr/code-du-travail/l3141-19),
  [L3141-13](https://code.travail.gouv.fr/code-du-travail/l3141-13)). Pendant ces
  deux semaines, le suppléant travaille seul, sans appeler le titulaire. Au
  retour, les deux corrigent la procédure là où il a bloqué.
- **Un chiffre suivi chaque mois** : le nombre de tâches critiques qu'une seule
  personne sait faire seule. Objectif : zéro à la fin de J2 (hypothèse). Les
  services Python, qui n'ont aucun titulaire, dépendent de la décision de la
  direction en J0. À partir de J3, le suivi compte aussi les tâches de
  production que moins de trois personnes savent faire : objectif zéro à la fin
  de J4. La troisième personne apprend par la rotation des tâches déjà prévues,
  sans jour de formation en plus (hypothèse, vérifiée à la fin de J3).

**Une mise en place progressive.** Les releases ne s'arrêtent pas pendant le
changement :

- en J0, les rôles sont proposés, puis confirmés avec les volontaires ;
- jusqu'à J2, l'Integration Team et la Production Team continuent leur travail
  actuel, en binôme avec les équipes produit ;
- en J2, dès que le pipeline d'une application est validé, son équipe produit
  prend la main sur ses releases.

**Point de vigilance.** En J1 et J2, l'équipe plateforme installe les nouveaux
outils tout en gardant une partie des tâches manuelles. Sa charge est relue
chaque mois ; si elle est trop forte, on décale une action.

### 3.2 Rôles et responsabilités

| Profil | Ce qui change | Responsabilités |
|---|---|---|
| CTO (Maryam Karim) | Suit la transformation par jalons | Valide les priorités, le budget, le RTO et le RPO |
| Responsable infrastructure (Diego) | Soutient la transformation auprès des équipes | Arbitre entre les équipes, valide le passage d'un jalon à l'autre, propose le budget |
| Expert DevOps | Rôle nouveau, rattaché à Diego | Pilote la transformation : feuille de route, premier pipeline, formation, suivi des indicateurs, soutien aux personnes en difficulté |
| Product Owner (rôle cité, absent de l'organigramme) | Un par produit, à nommer | Fixe les priorités du produit, y compris fiabilité, sécurité et accessibilité |
| Développeurs backend et frontend | Ne s'arrêtent plus au code | Écrivent les tests automatisés, relisent les merge requests, suivent leur application après la release |
| UX designers | Associés dès la conception et jusqu'aux tests | Intègrent l'accessibilité dans les maquettes et dans les critères d'acceptation |
| Référents Ops (2) | Travaillent dans les équipes produit | Préparent la production avec les Dev : monitoring, alertes, backups, procédures |
| Équipe plateforme (3) | Ne déploie plus à la main pour les autres | Maintient le pipeline et les outils, aide les équipes à les utiliser |
| Ahmed et Mathieu, si ces deux personnes sont volontaires | Appui aux autres équipes | Transmettent en binôme, l'une côté Dev, l'autre côté Ops. Savoir faire ne veut pas dire vouloir former : sinon, l'Expert DevOps anime |

Deux manques relevés par le rapport (section 2.2) reçoivent une réponse :

- **Les services Python.** Chaque équipe produit devient responsable du sien. La
  direction devra choisir entre former un développeur volontaire et recruter.
- **La sécurité.** Un référent et son suppléant sont choisis dans l'équipe
  plateforme. Ils suivent les alertes ; chaque équipe produit corrige les
  failles de son application.

### 3.3 Modalités de collaboration

**Cinq rituels légers**, ajoutés aux habitudes actuelles des équipes :

| Rituel | Quand | Participants | Résultat |
|---|---|---|---|
| Entretien individuel (annexe F) | Avant J0, puis une fois par jalon ; 30 min | Chaque personne et l'Expert DevOps | Souhaits, obstacles à lever, dates d'absence |
| Revue des métriques | Chaque mois | Expert DevOps (animation), Diego, Product Owners, un membre de chaque équipe | Métriques DORA, SLO et charge des équipes relus, une à trois actions décidées |
| Rétrospective de jalon | À la fin de chaque jalon | Toutes les équipes, avec l'Expert DevOps | Ce qu'on garde, ce qu'on change |
| Post-mortem sans recherche de coupable | Après chaque incident majeur | Les personnes concernées, Dev et Ops | Causes, actions correctives et responsables, par écrit |
| On-call partagé | Rotation à définir | Ops et développeurs expérimentés | Une personne joignable et un suppléant |

- **Post-mortem.** Il cherche les causes d'un incident sans accuser une personne
  ou une équipe
  ([Google, SRE Book](https://sre.google/sre-book/postmortem-culture/)).
- **On-call.** Pour être joignable jour et nuit avec un suppléant, Google estime
  qu'il faut au moins huit personnes
  ([SRE Book](https://sre.google/sre-book/being-on-call/)) ; GlossaPro a cinq
  Ops. La proposition est de commencer aux heures ouvrées. Au-delà, il s'agit
  d'une astreinte au sens du Code du travail, avec compensation obligatoire,
  délai de prévenance et repos
  ([Service Public](https://www.service-public.gouv.fr/particuliers/vosdroits/F20873)) :
  elle se prépare avec les ressources humaines.

**Outils de communication.**

- Jira pour les priorités et les tickets.
- GitLab pour le code, les revues, la configuration et la documentation
  technique.
- Un canal commun à Dev et Ops par produit, dans la messagerie de l'entreprise
  (outil à confirmer), pour les notifications du pipeline et les alertes.

**Qui décide ?** Une décision est prise au plus près du travail, et remonte
seulement si son risque l'exige.

| Décision | Qui décide | Condition |
|---|---|---|
| Fusionner un changement courant | Un pair de l'équipe produit, avec le rôle Maintainer | Pipeline vert |
| Fusionner un changement à risque (base de données, droits d'accès, infrastructure) | Le même pair, plus un référent Ops | Pipeline vert et rollback préparé |
| Lancer une release en production | L'équipe produit | Pipeline vert et tests en intégration réussis |
| Livrer un hotfix | L'équipe produit et son référent Ops | Mêmes contrôles automatiques ; post-mortem si l'incident est majeur |
| Changer un outil commun | L'équipe plateforme, avec l'accord de Diego | Grille de la section 5.1 |
| Changer une priorité, un budget ou un objectif | Maryam Karim | Proposition de Diego |

En cas d'imprévu, chaque niveau décide dans sa limite, et la décision remonte
dès qu'un dépassement est prévu. En l'absence de Diego, Maryam Karim arbitre
(annexe G.12).

### 3.4 Accompagnement au changement et formation

**Pourquoi commencer par les personnes.** Six personnes sur dix-neuf débutent, et
il n'y a qu'un expert de chaque côté (rapport, section 2.2). Ce n'est pas propre à
GlossaPro : dans l'enquête 2025 de la
[CNCF](https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/)
sur les technologies cloud, la première difficulté citée est le changement de
culture dans les équipes de développement (47 % des réponses).

L'accompagnement suit le modèle
[ADKAR](https://www.prosci.com/methodology/adkar), qui décrit les cinq étapes par
lesquelles une personne adopte un changement. Il répond à deux craintes
possibles, à vérifier avec les équipes : pour les Ops, perdre le contrôle de la
production ; pour les Dev, recevoir des tâches d'exploitation qu'ils ne
maîtrisent pas.

| Étape | Objectif | Actions chez GlossaPro |
|---|---|---|
| Awareness | Comprendre pourquoi changer | Présenter à tous les chiffres du rapport et l'objectif : moins d'attente et d'incidents, pas moins de postes |
| Desire | Avoir envie de participer | Écouter chaque personne en entretien ; faire choisir aux équipes l'ordre des quick wins ; montrer les premiers gains |
| Knowledge | Savoir comment faire | Plan de formation ci-dessous |
| Ability | Réussir en pratique | Binômes Dev et Ops sur l'application pilote ; droit à l'erreur hors production |
| Reinforcement | Faire durer | Revue mensuelle, réussites partagées, procédures tenues à jour |

Pour les Ops, le contrôle ne disparaît pas : il passe dans des règles écrites
dans le pipeline, qu'ils définissent. Pour les Dev, les tâches d'exploitation
arrivent progressivement, avec un référent Ops dans l'équipe.

**Proposer avant d'arbitrer.** Face à une réticence, on avance dans cet ordre,
inspiré de
[Kotter et Schlesinger](https://hbr.org/2008/07/choosing-strategies-for-change) :

1. **Expliquer** la raison du changement, avec les chiffres du rapport.
2. **Associer** : l'équipe choisit comment faire et dans quel ordre.
3. **Aider** : atelier, binôme, temps libéré.
4. **Négocier** : adapter le rôle, le rythme ou le format.
5. **Arbitrer** : Diego décide, seulement si la sécurité, la loi ou les données
   des clients sont en jeu.

Récompenses et sanctions ne sont pas des leviers de ce projet. Une personne
s'engage davantage quand elle garde des choix, se sent compétente et se sent
entourée
([Deci, Olafsen et Ryan, 2017](https://doi.org/10.1146/annurev-orgpsych-032516-113108)).

**Compétences et envie d'apprendre.** En J0, chaque personne indique d'abord
elle-même son niveau, de 0 à 3 (section 3.1), ce qu'elle souhaite apprendre et si
elle accepte de transmettre ; elle en parle ensuite avec l'Expert DevOps (modèle
vide en annexe F). La matrice est revue à la fin de chaque jalon. Elle sert à :

- repérer la compétence perdue si une personne s'absente ou part ;
- former d'abord les volontaires, qui aident ensuite les autres s'ils le
  souhaitent ;
- composer les binômes.

Elle ne sert jamais à noter une personne. La version remplie reste interne.

**Signaux d'alerte.** On observe des faits de travail, pas une personnalité. Ni
l'âge ni l'ancienneté ne disent si quelqu'un refusera un changement : la cause se
cherche en entretien.

| Ce qu'on observe | Ce que cela peut vouloir dire | Première réponse |
|---|---|---|
| Retards répétés, trop de tâches ouvertes | Surcharge | Retirer ou décaler une tâche, puis redistribuer avec l'accord de l'équipe |
| Absence aux ateliers, silence en réunion | Retrait, gêne ou manque de temps | Entretien, puis un autre format ou un autre horaire |
| Retour aux anciennes méthodes | Raison mal comprise, ou manque de pratique | Repartir de l'étape ADKAR qui bloque |
| Refus d'un binôme | Charge, méthode ou entente | Autre binôme, démonstration ou procédure écrite ; Diego arbitre si la tâche est critique |
| Désaccord répété entre deux personnes ou deux équipes | Objectifs ou règles peu clairs | Écouter chacun, puis ensemble ; écrire la règle retenue |

**Soutenir une personne en difficulté.** L'Expert DevOps écoute, cherche la cause
dans l'organisation du travail, allège la charge et prend lui-même une part des
tâches si besoin. Une charge forte se supporte mieux avec de l'autonomie et du
soutien (modèle de Karasek,
[INRS](https://www.inrs.fr/risques/psychosociaux/facteurs-risques.html)). Il ne
pose pas de diagnostic. Si la santé semble en jeu, il oriente la personne vers
Diego, les ressources humaines ou le médecin du travail : protéger la santé des
salariés est une obligation de l'employeur
([L4121-1](https://code.travail.gouv.fr/code-du-travail/l4121-1)).

**Plan de formation.**

| Thème | Public | Format | Jalon |
|---|---|---|---|
| Git, merge requests et revue de code | Ops, débutants | Atelier, puis pratique en binôme | J0 |
| Gestion des secrets et failles courantes | Tous | Atelier court | J0 |
| Backup et restore | Équipe plateforme, référents Ops | Exercice de restore chronométré | J0 et J1 |
| Monitoring, alertes et SLO | Ops, développeurs backend | Atelier sur les dashboards de GlossaPro | J1 |
| Tests automatisés et GitLab CI | Développeurs, Integration Team | Atelier sur les tests en J1, puis pratique sur l'application pilote | J1 et J2 |
| Ansible | Équipe plateforme, référents Ops | Pratique sur les scripts existants | J2 |
| Accessibilité numérique | Développeurs frontend, UX designers | Formation, puis audit commenté | J3 |
| OpenTofu et bases du cloud | Équipe plateforme, référents Ops | Formation, puis environnement de test | J4 |

Chaque formation s'appuie sur un cas réel de GlossaPro. Les supports sont
accessibles aux personnes en situation de handicap (titres structurés,
sous-titres des vidéos, textes alternatifs).

**Mesurer l'effet des formations.** Une seule mesure par niveau du modèle de
[Kirkpatrick](https://www.kirkpatrickpartners.com/the-kirkpatrick-model/), pour
ne pas alourdir le suivi :

| Niveau | Question | Mesure |
|---|---|---|
| 1. Réaction | La formation est-elle jugée utile ? | Une question en fin d'atelier, notée de 1 à 5 : « Cet atelier vous servira-t-il dans votre travail ? » |
| 2. Apprentissage | La personne sait-elle faire ? | Le niveau de 0 à 3 de la matrice, avant et après |
| 3. Comportement | La pratique change-t-elle au travail ? | Une pratique vue dans GitLab à l'échelle de l'équipe, par exemple la part des merge requests qui ajoutent des tests |
| 4. Résultats | Le projet en profite-t-il ? | Les métriques DORA de la section 5.2 |

Comme les métriques, ces mesures ne servent jamais à noter une personne.

**Ce qui est compté, ce qui ne l'est pas.**

- **Dans le planning** : les ateliers internes ci-dessus, soit 93 jours de travail
  des équipes (estimation), compris dans les charges de la section 4.4.
- **En plus** : la préparation des ateliers, faite par l'Expert DevOps. Si Ahmed ou
  Mathieu en anime un, son temps de préparation est ajouté à la charge.
- **Sur décision de la direction** : les formations externes. Elles demandent un
  budget et des jours qui ne sont pas dans ce plan. Hypothèse de départ : aucun
  budget supplémentaire. Restent alors les ateliers internes, la formation en
  situation de travail, les ressources gratuites et une demande de financement à
  l'opérateur de compétences (annexe G.10).

## 4. Stratégie d'automatisation et d'amélioration des processus

### 4.1 Quick wins

Un quick win donne un résultat visible en peu de temps, sans gros
investissement. Pour les choisir, les actions du rapport sont classées selon
leur impact et leur effort
([PICK chart, TU Dublin](https://www.tudublin.ie/media/about/lean-hub/PICK-Chart-V0.2-PDCA-ALL.pdf)).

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

**Description du schéma.** Les six quick wins (QW1 à QW6) se trouvent dans la case
*Implement* : fort impact et faible effort, à faire tout de suite. Le pipeline
complet, le monitoring, les backups et la redondance (LB : load balancer) sont
dans *Challenge* : fort impact, mais effort élevé, à planifier. Le remplacement
de Redis par Valkey est dans *Possible*. Rien n'est à abandonner (*Kill*). Les
positions sont une estimation, à revoir avec les équipes.

| N° | Quick win | Impact | Effort | Problèmes et besoins |
|---|---|---|---|---|
| QW1 | Remplacer les cinq approbations par **une revue par un pair et un pipeline vert obligatoire** | Élevé : cible les 24 h d'attente ajoutées en moyenne par les approbations | Faible : décision de la direction et réglage de GitLab | P1, B7 |
| QW2 | Remplacer les messages manuels S07 et S10 par des **notifications automatiques** : en fin de build, l'outil de CI prévient l'équipe suivante ; le changement de statut du ticket Jira la prévient aussi | Élevé : deux transmissions manuelles en moins (4 h de retard au dernier déploiement majeur) | Faible : réglage d'outils déjà en place | P1, B1 |
| QW3 | Activer à chaque commit la **détection de secrets** (gitleaks, plus celle de GitLab) et l'**analyse statique** de base de GitLab | Élevé : failles et secrets vus avant la production | Faible : modèles fournis par GitLab, gratuits ; un runner à installer | P2, B3 |
| QW4 | **Sortir les secrets** des scripts et des configurations, les ranger dans le coffre de l'outil qui les utilise (variables protégées de GitLab, identifiants de Jenkins tant qu'il reste en place), puis changer ceux qui ont été exposés | Élevé : risque de fuite réduit | Faible à moyen : inventaire, puis renouvellement | P2, B3 |
| QW5 | Ranger les **scripts des Ops dans un dépôt Git** | Moyen : historique, partage, relecture | Faible | P5, B6 |
| QW6 | Faire un **premier exercice de restore** de la base PostgreSQL sur un serveur de test, et le chronométrer | Élevé : prouve qu'on sait restaurer et mesure le délai réel | Faible : une demi-journée de l'équipe Ops (estimation) | P4, B4 |

Les précisions de mise en œuvre sont en annexe D.

### 4.2 Actions prioritaires

Les actions plus lourdes sont des projets planifiés. Elles reprennent les
priorités du rapport (section 5) ; le détail est dans le document technique
(sections 2 à 4).

| Priorité | Action | Besoins | Outils retenus |
|---|---|---|---|
| 1 | Corriger les 5 failles urgentes, dès le jalon J0 | B3 | — |
| 1 | Backups automatisés (en continu pour PostgreSQL), règle 3-2-1 avec copie chiffrée hors ligne et hors site, test de restore régulier | B4 | pgBackRest (PostgreSQL), mongodump (MongoDB) |
| 1 | Monitoring et alertes centralisés | B5 | Prometheus, Grafana, Loki |
| 2 | Pipeline automatisé du commit à la production, avec tests et contrôles de sécurité ; release en production déclenchée par une personne | B1, B2, B3 | GitLab CI, SonarQube, Trivy, gitleaks |
| 2 | Configuration des serveurs décrite dans Git | B6 | Ansible |
| 2 | Chemin court et contrôlé pour les hotfixes | B9 | GitLab CI |
| 3 | Registries de GitLab à la place d'Artifactory ; arrêt de Jenkins | B10 | GitLab |
| 3 | Audit d'accessibilité, puis contrôle à chaque livraison | B12 | Audit RGAA, axe-core |
| 3 | Composants critiques doublés et charge répartie ; backup continu de MongoDB | B8, B4 | Ansible, load balancer, Percona Backup for MongoDB |
| 4 | Infrastructure pilotée par API, coffre de secrets, mesures d'écoconception, inventaire cryptographique | B6, B3, B13, B14 | OpenTofu, OpenBao, RGESN |
| 1 à 4 | Formation des équipes, répartie sur tous les jalons | B11 | Plan de la section 3.4 |

La colonne « Besoins » renvoie au rapport (section 3.1). Chacun des
quatorze besoins a au moins une réponse : B7, les cinq approbations, est
traité par le quick win QW1 (section 4.1).

### 4.3 Solutions pour le pipeline et l'automatisation

Les outils ont été comparés dans le rapport (section 4), avec une grille
pondérée. En résumé :

- **GitLab CI** porte le pipeline, et les registries de GitLab remplacent
  Artifactory : deux outils de moins.
- **Les contrôles de sécurité** sont automatiques à chaque changement : gitleaks
  pour les secrets, Trivy pour les composants, SonarQube pour le code.
- **Ansible**, déjà présent, décrit la configuration des serveurs dans Git ;
  OpenTofu viendra ensuite pour créer l'infrastructure par API.
- **Licences.** Les outils ajoutés sont open source et maintenus, et les
  fonctions de GitLab retenues existent dans l'offre gratuite. Le coût principal
  est le temps de prise en main, prévu dans la formation.

**L'architecture en un coup d'œil**, à la fin de J3 (schéma complet : document
technique, section 2.4) :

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

**Description du schéma.** Une équipe produit propose un changement dans GitLab,
qui le construit, le teste et le contrôle. La version est d'abord installée en
intégration. Si tout va bien, une personne déclenche la release en production.
Les utilisateurs entrent par l'API gateway, qui répartit les demandes entre les
exemplaires de chaque service. La production envoie ses métriques au monitoring,
qui alerte les équipes, et ses données vers les backups.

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

Un pipeline de démonstration sur GitHub Actions accompagne cette proposition ;
son [README](../README.md) explique comment le transposer dans GitLab CI.

### 4.4 Approche itérative : jalons et cycles de feedback

Chaque jalon a un critère de sortie vérifiable : on ne passe au suivant que
lorsqu'il est atteint.

| Jalon | Contenu | Critère de sortie |
|---|---|---|
| J0 · Quick wins et urgences | Correction des 5 failles urgentes ; QW1 à QW6 ; entretiens individuels ; référents et suppléants confirmés ; première mesure des métriques DORA | Les 5 failles sont corrigées ; les 6 quick wins sont en place ; chaque référent et chaque suppléant a accepté son rôle ; les valeurs de départ sont connues |
| J1 · Protéger | Autres actions de priorité 1 | Aucun secret détecté dans les dépôts ; backups conformes au RPO fixé par la direction et restore testé, pour PostgreSQL et MongoDB ; une copie hors ligne gardée sur un autre site ; alertes centralisées |
| J2 · Accélérer | Actions de priorité 2, d'abord sur l'application pilote (interface de GlossaLearn), puis sur GlossaFlow, enfin sur les services de GlossaLearn | Déploiement en intégration sans intervention manuelle ; release en production automatisée, déclenchée par une personne ; tests et contrôles de sécurité bloquants |
| J3 · Regrouper et fiabiliser | Actions de priorité 3 | Jenkins et Artifactory arrêtés ; audit RGAA fait ; composants critiques doublés ; MongoDB restauré à un instant précis lors d'un test |
| J4 · Transformer | Actions de priorité 4 | Infrastructure décrite en code ; secrets dans un coffre centralisé |

**Calendrier et ressources.** Le mois 1 commence quand la direction valide la
proposition. Une journée (j) est le travail d'une personne pendant un jour.

| Jalon | Mois | Charge estimée | À réunir avant de commencer |
|---|---|---|---|
| J0 | 1 | 53 j | Accord de la direction, équipes informées |
| J1 | 2 et 3 | 107 j | RTO et RPO fixés, capacité des serveurs connue, matériel de backup |
| J2 | 4 à 7 | 191 j | Un restore réussi |
| J3 | 8 à 10 | 129 j | Toutes les applications dans GitLab CI, serveurs assez puissants |
| J4 | 11 et 12 | 66 j | Serveurs décrits dans Ansible |
| **Total** | **12 mois** | **546 j** | |

- **Comment lire ce total.** Les 546 j se répartissent entre 19 personnes.
  L'équipe plateforme y consacre la moitié de son temps, les référents Ops 40 %
  et les équipes produit 10 %, soit 70 j par mois, congés et jours fériés déjà
  retirés. Ces parts sont des hypothèses, à valider avec Diego.
- **Un jour sur cinq libre.** Dans chaque jalon, la charge de chaque équipe ne
  dépasse pas 80 % de son temps réservé ; sur l'année, elle en représente 65 %.
  Cette marge fait partie du temps réservé au projet, comme la réserve pour aléas
  (*contingency reserve*) du PMBOK fait partie de son budget (document technique,
  annexe B). Elle couvre les absences courtes et les incidents ; une longue
  absence est couverte par le suppléant (section 3.1). L'Expert DevOps l'utilise
  à l'intérieur d'un jalon ; décaler un jalon reste la décision de Diego. Un jour
  non utilisé revient au travail habituel de l'équipe. Le pilotage (Expert DevOps
  et Diego) s'ajoute à ce total.
- **Périodes à éviter.** Le projet démarre au retour d'une période de congés, pas
  juste avant. Aucune étape risquée n'a lieu lors d'un pic de GlossaLearn ni
  pendant les congés de fin d'année ; pendant les autres vacances scolaires,
  seulement si deux personnes formées sont présentes (document technique,
  section 4.1). Avec un départ en janvier 2027, la première release du pilote
  attend la fin des épreuves écrites de juin, et rien ne change en production à
  partir du vendredi 17 décembre, veille des vacances. Le calendrier mois par
  mois et un contrôle de charge avec de vrais congés sont en annexe G.8.
- **Précision.** C'est un ordre de grandeur : le besoin réel peut aller de 410 à
  955 j environ. Dans le cas le plus défavorable, J4 est reporté ; ce qui protège
  et accélère passe d'abord.
- **Achats à faire chiffrer.** Indispensable : le matériel de backup. Selon la
  capacité actuelle : un serveur de plus. En option : formations externes, audit
  RGAA par un prestataire, GitLab Premium. Aucun montant n'est avancé sans devis.
  Hypothèse de départ : aucun budget supplémentaire en dehors du matériel de
  backup. La réponse prévue à chaque refus est dans le document technique
  (section 4.3).

Le calendrier détaillé, les responsables et les références de ces valeurs sont
dans le document technique (section 4 et annexes A et B).

**Application pilote.** L'interface de GlossaLearn passe la première dans le
nouveau pipeline : elle n'a pas de base de données, et son équipe compte un
expert. Sa migration tombe aux mois 5 et 6, peut-être pendant la préparation des
examens, quand GlossaLearn est le plus chargé : elle se fait et se teste alors
en intégration, et la première release avec GitLab CI attend la fin des
épreuves écrites (annexe G.8). L'ancienne chaîne reste disponible jusqu'à la
validation de la nouvelle.

**GlossaFlow juste après.** C'est là que les délais de déploiement pèsent le plus,
mais l'équipe n'a pas d'expert : le pilote règle les premières difficultés avant
son tour. Dès J0, la revue unique (QW1) réduit déjà son attente. Les deux
services de GlossaLearn suivent.

**Backups.** La base de GlossaFlow (PostgreSQL) est sauvegardée en continu dès
J1 : la perte visée est d'environ une minute. Celle de GlossaLearn (MongoDB) est
d'abord copiée à intervalles réguliers, puis en continu à partir de J3, par
tranches de 10 minutes par défaut. La perte acceptée (RPO) est à valider par la
direction. Une copie chiffrée est gardée hors ligne, sur un autre site
(rapport, section 4.4).

**Cycles de feedback.**

- Les métriques sont relues chaque mois : elles montrent si une étape accélère la
  livraison sans la rendre moins stable.
- Chaque jalon se termine par une rétrospective : ce qui a marché, ce qui bloque,
  ce qu'on change.
- Les ajustements sont décidés avec la direction technique et notés dans le plan.

### 4.5 Intégration avec les outils et processus existants

Pas de changement brutal : l'ancien et le nouveau cohabitent le temps de la
transition.

- **Jenkins.** Les pipelines passent dans GitLab CI une application à la fois.
  Jenkins construit les autres et s'arrête quand la dernière a migré.
- **Artifactory.** Il reçoit les applications non migrées, passe en lecture seule
  après la dernière migration, puis est arrêté.
- **Jira** est gardé et relié à GitLab, pour suivre un changement du ticket
  jusqu'à la production.
- **Ansible** reprend les scripts des Ops, à partir du dépôt Git créé en QW5.
- **Monitoring.** Si GlossaPro utilise déjà Zabbix pour les serveurs, il peut être
  gardé ; Prometheus prend en charge les applications et les SLO.
- **Bases de données.** PostgreSQL et MongoDB sont gardées. Tout regrouper sur
  PostgreSQL demanderait de modifier GlossaLearn : c'est une évolution à étudier
  plus tard (rapport, section 4.8).

### 4.6 Effets sur la performance et la disponibilité

Chaque solution répond à un problème relevé dans le rapport annuel. Les effets
sont des objectifs, vérifiés par les métriques de la section 5.2.

| Problème constaté | Solution | Effet attendu | Jalon |
|---|---|---|---|
| Panne ou attaque découverte après une heure | Monitoring et alertes centralisés | Équipe prévenue en quelques minutes | J1 |
| Incident résolu en 4 h en moyenne | Alertes, procédures écrites, on-call ; rollback automatisé en J2 | 1 h | J1 à J3 |
| Données perdues après un incident matériel | Backups continus et restore testé | Environ une minute de données au maximum pour PostgreSQL | J1 |
| Déploiements de GlossaFlow en 8 h, avec un impact sur la disponibilité | Pipeline automatisé, tests bloquants | 2 h, et moins d'erreurs en production | J2 |
| GlossaLearn disponible à 85 % pendant une campagne | API gateway et services doublés, base MongoDB en trois copies | 99,5 % sur 30 jours, soit 3 h 36 d'arrêt au plus | J3 |
| GlossaLearn répond en 30 s pendant un pic | Charge partagée entre deux exemplaires ; load test avant chaque campagne | 5 s au plus | J3 |
| Attaque DDoS : 1 h d'interruption | Alerte sur le trafic et filtrage par l'opérateur Internet ou l'hébergeur ; nombre de requêtes limité par adresse à l'API gateway, en J3 | Interruption plus courte ; aucune protection n'est totale | J1 et J3 |
| GlossaFlow traite un document en 15 min pour 5 visées | Mesure du temps de chaque étape | Cause identifiée ; aucun gain promis à ce stade | J1 |

**Avant une campagne**, un load test simule l'affluence attendue. Il vérifie aussi
qu'un exemplaire tient la charge seul, au cas où l'autre tomberait en panne.

**Trois limites à connaître.**

- **Pas de scalabilité automatique la première année.** Ajouter un exemplaire
  reste une action préparée par une personne. Kubernetes saurait le faire seul ;
  c'est une évolution, après la montée en compétences.
- **Un exemplaire de secours, pas deux.** Google conseille d'en prévoir deux de
  plus que le nécessaire
  ([SRE Book](https://sre.google/sre-book/service-best-practices/)). Avec
  4 serveurs physiques, un seul est plus réaliste pour commencer.
- **Aucune protection totale contre les attaques DDoS.** Face à une grosse
  attaque, il faut aussi l'aide de l'opérateur Internet
  ([guide de l'ANSSI](https://www.cybermalveillance.gouv.fr/medias/2019/11/NP_Guide_DDoS.pdf)).

## 5. Critères d'évaluation et bonnes pratiques

### 5.1 Critères d'évaluation et d'acceptation

Les mêmes critères servent pendant toute la transformation, pour que les choix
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
- sa procédure est écrite et a été suivie par une autre personne que son auteur ;
- un retour à l'ancienne solution reste possible jusqu'à cette validation.

### 5.2 Métriques de suivi

Les valeurs et leurs sources sont détaillées dans le rapport (section 3.3). Les
cibles marquées d'un astérisque sont des propositions à valider par la direction.

| Métrique | Aujourd'hui | Cible | Qui la suit |
|---|---|---|---|
| Deployment frequency (DORA) | Non documentée | À fixer après la première mesure ; repère de DORA : au moins une fois par semaine | Équipes produit |
| Change lead time (DORA) | Environ 34 h 30 en moyenne, à partir de la préparation de la release | Moins d'un jour * | Équipes produit |
| Change fail rate (DORA) | Non mesurée | Valeur de départ à établir, puis à réduire | Équipes produit |
| Failed deployment recovery time (DORA) | Non mesurée séparément | 1 h | Équipes produit et plateforme |
| Deployment rework rate (DORA) | Non mesurée | Valeur de départ à établir | Équipes produit |
| Délai d'approbation d'un déploiement | 24 h en moyenne | À fixer avec la direction en J0 | Diego |
| Durée d'un déploiement | 8 h | 2 h | Équipe plateforme |
| Tests automatisés | 40 % | 80 % | Équipes produit |
| Détection d'un incident | 1 h, dans deux cas | Quelques minutes, par une alerte automatique * | Équipe plateforme |
| Résolution d'un incident | 4 h en moyenne | 1 h | Ops et équipes produit |
| Perte de données maximale (RPO) | 3 % des transactions des dernières 24 h perdues lors d'un incident | Environ 1 minute pour PostgreSQL * ; à fixer pour MongoDB | Équipe plateforme |
| Disponibilité de GlossaLearn (SLO) | 85 % pendant une campagne | 99,5 % sur 30 jours | Équipe GlossaLearn |
| Temps de réponse de GlossaLearn (SLO) | 30 s pendant un pic | 5 s au plus | Équipe GlossaLearn |
| Traitement d'un document par GlossaFlow (SLO) | 15 min | 5 min au plus | Équipe GlossaFlow |

La marge de chaque équipe et le nombre de tâches critiques qu'une seule personne
sait faire sont suivis à part, à la revue mensuelle (section 5.4).

GlossaPro déploie déjà, mais ses documents ne disent pas à quel rythme. Ce rythme
se relève en J0 dans l'historique des releases ; la cible est fixée ensuite avec
la direction.

Deux règles évitent les mauvais usages :

- la vitesse et la stabilité se lisent **ensemble** : livrer plus souvent n'est un
  progrès que si les incidents n'augmentent pas ;
- les métriques servent à améliorer le système, **jamais à noter une personne** ou
  à classer les équipes.

### 5.3 Bonnes pratiques

| Domaine | Pratiques retenues | Vérification |
|---|---|---|
| Sécurité | Contrôles à chaque changement (gitleaks, SonarQube, Trivy) ; secrets hors du code ; droits limités au nécessaire ; backups selon la règle 3-2-1 | Pipeline bloqué si une faille critique ou un secret est trouvé ; restore testé |
| Accessibilité numérique | Audit RGAA des deux applications ; accessibilité dans les critères d'acceptation ; déclaration d'accessibilité et moyen de signaler un problème ; outils internes et documents accessibles aussi | axe-core à chaque livraison ; audit manuel et tests avec un lecteur d'écran, car un outil automatique ne trouve pas tous les défauts |
| Impact écologique | Mesurer d'abord ; serveurs dimensionnés au plus juste ; environnements de test arrêtés hors des heures de travail ; cache de la CI ; artifacts anciens supprimés | Consommation des serveurs et durée des pipelines suivies dans Grafana |

Le détail et les références (RGAA, RGESN, RGPD, ANSSI) sont dans le rapport,
sections 2.4 et 3.4.

### 5.4 Revue et amélioration continue

| Fréquence | Revue | Question posée |
|---|---|---|
| Chaque mois | Métriques DORA et SLO | Livre-t-on plus vite sans perdre en stabilité ? |
| Chaque mois | Charge et avancement | Les jours réels dépassent-ils les jours prévus ? Une équipe dépasse-t-elle 80 % de charge ? Combien de tâches critiques une seule personne sait-elle faire ? |
| À chaque incident majeur | Post-mortem | Qu'est-ce qui a permis l'incident, et que change-t-on ? |
| À la fin de chaque jalon | Rétrospective, critères de sortie et stress test du plan (annexe G.11) | Peut-on passer au jalon suivant ? Le plan tient-il face aux quatre scénarios ? |
| Chaque trimestre | Restore depuis la copie hors ligne ; versions et fins de support des outils | Sait-on encore restaurer ? Un outil est-il à remplacer ? |
| Chaque année | Grille des outils, objectifs, obligations légales | Les choix sont-ils encore adaptés à l'entreprise ? |

La charge est le premier signal de retard : elle se voit avant la fin du jalon.

Chaque action décidée a un responsable et une date, et elle est suivie dans Jira.
Une action non faite est rediscutée à la revue suivante.

## 6. Conclusion

**Points clés.**

- **Une organisation plus simple.** Deux équipes produit livrent et suivent leur
  application ; une équipe plateforme leur fournit les outils.
- **Moins d'outils.** GitLab remplace progressivement Jenkins et Artifactory.
- **Une avancée par étapes**, avec des critères de sortie vérifiables.
- **Des décisions appuyées sur des mesures**, relues chaque mois, sans juger les
  personnes.

Les bénéfices attendus sont dans la synthèse, en tête de document.

**Décisions attendues de la direction.**

1. Remplacer les cinq approbations par une revue selon le risque.
2. Fixer le RTO, le RPO de chaque base et la fréquence de la copie hors ligne.
3. Choisir les horaires de l'on-call : heures ouvrées, ou astreinte plus large.
4. Former un développeur volontaire ou recruter pour les services Python, et dire
   si un budget est ouvert pour des formations externes.
5. Nommer un Product Owner par produit.
6. Faire chiffrer le matériel de backup et confirmer le temps réservé à chaque
   équipe (section 4.4).
7. Confirmer les points inconnus : capacité des serveurs, édition de GitLab, outil
   de monitoring actuel, messagerie, protection anti-DDoS de l'opérateur,
   emplacement des serveurs (salle de l'entreprise ou hébergeur), effectif de
   l'entreprise et ville du siège (annexe G).

**Prochaines étapes.**

| Étape | Responsable |
|---|---|
| Valider cette proposition et les décisions ci-dessous | Maryam Karim |
| Présenter la démarche aux équipes et animer le pre-mortem (annexe G.11), puis recevoir chaque personne en entretien | Expert DevOps, avec Diego |
| Proposer les rôles aux volontaires, puis confirmer les référents et les suppléants | Diego, sur proposition de l'Expert DevOps |
| Corriger les 5 failles urgentes | Équipes produit, avec l'équipe plateforme |
| Lancer les quick wins et mesurer les valeurs de départ | Toutes les équipes, coordonnées par l'Expert DevOps |

**Conditions de succès.**

- Les équipes participent aux choix, et leurs craintes sont entendues. Aucun rôle
  n'est attribué sans en parler d'abord avec la personne.
- La direction soutient la démarche et protège du temps pour la formation et les
  quick wins.
- Un jalon n'est pas déclaré terminé tant que ses critères ne sont pas atteints.
- La charge de l'équipe plateforme est surveillée : mieux vaut décaler une action
  que tout mener en même temps.

## Annexes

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
8. **Nous disons quand la charge est trop forte.** Demander de l'aide tôt
   n'est pas un échec.

### Annexe B. Étude de cas : un déploiement difficile, avant et après

Le rapport annuel cite plusieurs difficultés lors de déploiements récents
(p. 3, 6 et 9). Elles sont réunies ici pour illustrer les changements proposés ;
le rapport ne précise pas s'il s'agit toujours du même déploiement.

| Ce qui s'est passé | Ce qui change | Jalon |
|---|---|---|
| Erreurs de communication entre équipes : 4 h de retard | Notifications automatiques, puis pipeline sans transmission manuelle | J0, puis J2 |
| 15 % des builds en erreur au dernier déploiement, à cause de l'intégration entre GitLab et Jenkins | Build dans GitLab CI : plus de synchronisation entre deux outils | J2 |
| 10 bugs critiques découverts en production | Tests automatisés à chaque changement, bloquants en cas d'échec | J2 |
| 12 h de délai, avec un impact sur la disponibilité | Release automatisée, déclenchée par une personne, avec un rollback préparé pour les changements à risque | J2 |
| 24 h d'attente en moyenne pour les approbations | Une revue selon le risque et un pipeline vert | J0 |

Limite : ces changements réduisent les causes connues, mais ne garantissent pas
l'absence d'incident. Le post-mortem sert justement à traiter les causes qui
n'avaient pas été prévues.

### Annexe C. Glossaire

| Terme | Définition simple |
|---|---|
| Artifact | Fichier produit par un build, prêt à être installé |
| Backup | Copie des données, gardée à part pour pouvoir les retrouver |
| Build | Transformation du code en application exécutable |
| CI/CD | Continuous Integration / Continuous Delivery : construire, tester et préparer la livraison automatiquement à chaque changement |
| Déploiement | Installation d'une version dans un environnement |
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
| Pre-mortem | Atelier où l'on imagine que le projet a échoué, pour en trouver les causes avant qu'elles arrivent |
| Quick win | Action utile, rapide et peu coûteuse |
| Registry | Espace de stockage des artifacts ou des images de containers |
| Release | Mise à disposition d'une nouvelle version aux utilisateurs |
| Restore | Remise en place des données à partir d'un backup |
| RGAA | Référentiel général d'amélioration de l'accessibilité |
| RGESN | Référentiel général d'écoconception de services numériques |
| RPO | Recovery Point Objective : quantité de données qu'on accepte de perdre |
| RTO | Recovery Time Objective : durée d'interruption maximale acceptée |
| Rollback | Retour à la version précédente quand la nouvelle pose problème |
| Runner | Machine qui exécute les étapes du pipeline |
| SAST | Static Application Security Testing : recherche de failles dans le code, sans l'exécuter |
| SLO | Service Level Objective : niveau de service visé, par exemple 99,5 % de disponibilité |
| Smoke test | Vérification rapide, juste après une installation, que l'essentiel fonctionne |
| SRE | Site Reliability Engineering : pratiques qui confient la fiabilité de la production à des ingénieurs qui automatisent l'exploitation |
| Stress test d'un plan | Confrontation d'un plan à plusieurs scénarios, pour voir s'il tient |

### Annexe D. Quick wins : précisions de mise en œuvre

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

### Annexe E. Les orientations vues par le cadre CALMS

CALMS (Culture, Automation, Lean, Measurement, Sharing) sert de grille de
contrôle
([Atlassian](https://www.atlassian.com/fr/devops/frameworks/calms-framework)) :
une démarche DevOps doit couvrir ces cinq dimensions.

| Pilier | Ce qu'il veut dire chez GlossaPro | Actions de la proposition | Besoins (B) et problématiques (P) |
|---|---|---|---|
| Culture | Responsabilité partagée de la production ; fin des silos Dev et Ops | Équipes produit avec Dev et Ops ensemble ; post-mortems sans recherche de coupable (section 3) | B11, P5 |
| Automation | Ce qui est répétitif est fait par le pipeline | GitLab CI, tests et contrôles de sécurité automatiques, Ansible pour la configuration | B1, B2, B3, B6 |
| Lean | Supprimer les attentes et les transmissions | Une revue au lieu de cinq approbations ; notifications automatiques à la place des messages S07 et S10 | B7, P1 |
| Measurement | Décider avec des chiffres | Les 5 métriques DORA, les SLO et les objectifs du rapport annuel (rapport, section 3.3) | B5 |
| Sharing | Les mêmes outils et la même information pour tous | Un seul GitLab, scripts des Ops dans Git, documentation commune, retours d'expérience partagés | B6, B10 |

Aucun pilier n'est vide. Le plus difficile est la culture : elle ne s'achète pas
avec un outil, d'où la place donnée à l'organisation et à l'accompagnement
(section 3).

### Annexe F. Facteur humain : modèles, entretien, matrice et risques

**Modèles étudiés.** Aucun ne suffit seul. Les pratiques les mieux étayées par la
recherche sont simples : poser un diagnostic, écouter, traiter chacun avec équité,
montrer de petits succès et corriger en route
([Rousseau et ten Have, 2022](https://cebma.org/assets/Uploads/Rousseau-Ten-Have-2022.pdf)).

| Modèle | Ce qu'il apporte | Choix pour GlossaPro |
|---|---|---|
| [ADKAR](https://www.prosci.com/methodology/adkar) | Trouver l'étape où une personne bloque | Retenu : trame de l'accompagnement |
| [Kotter et Schlesinger](https://hbr.org/2008/07/choosing-strategies-for-change) | Six réponses à une réticence, de l'explication à la contrainte | Retenu, sans la manipulation ; la contrainte reste l'exception |
| [Autodétermination](https://doi.org/10.1146/annurev-orgpsych-032516-113108) (Deci et Ryan) | Trois besoins qui soutiennent la motivation : autonomie, compétence, lien aux autres | Retenu : volontariat et choix laissés aux équipes |
| Karasek, cité par l'[INRS](https://www.inrs.fr/risques/psychosociaux/facteurs-risques.html) | Équilibre entre la charge, l'autonomie et le soutien | Retenu : réponse à la surcharge |
| Sécurité psychologique ([Edmondson, 1999](https://doi.org/10.2307/2666999) ; [DORA](https://dora.dev/capabilities/generative-organizational-culture/)) | Pouvoir signaler une erreur ou demander de l'aide sans crainte | Retenu : post-mortem et charte d'équipe |
| Matrice de compétences ([Management 3.0](https://management30.com/practice/competency-matrix/) ; [OpenClassrooms](https://openclassrooms.com/fr/courses/7906236-ameliorez-l-efficacite-de-votre-equipe/8043531-definissez-le-niveau-actuel-des-competences)) | Voir les manques, qui peut transmettre, et le niveau de chacun, de 0 à 3 | Retenu, avec le souhait d'apprendre en plus. L'industrie utilise une échelle proche, ILUO, mais le sens des lettres varie selon les sources : non reprise |
| [Slack](https://martinfowler.com/bliki/Slack.html) et [cool-down](https://basecamp.com/shapeup/2.2-chapter-08) | Du temps laissé libre pour les imprévus | Retenu : un jour sur cinq libre par équipe et par jalon. Shape Up laisse 2 semaines libres après 6 semaines de travail, soit 25 % |
| Réserve pour aléas du PMBOK, *contingency reserve* ([manuel fondé sur le PMBOK 6](https://pressbooks.ulib.csuohio.edu/projectmanagement2ndedition/chapter/9-4-establishing-the-project-budget/)) | Une marge comptée dans le coût prévu du projet, au vu de tous | Retenu : la marge est présentée à la direction, pas cachée |
| Kotter, huit étapes | Mobiliser une grande organisation | Écarté : lourd pour 19 personnes, et jamais testé en entier ([Appelbaum et al., 2012](https://doi.org/10.1108/02621711211253231)) |
| Lewin, trois phases | Décrire un changement dans ses grandes lignes | Écarté : trop général pour guider des actions concrètes |
| Tests de personnalité, classement en alliés et opposants | Ranger les personnes | Écartés : une étiquette n'explique rien, et la loi limite les questions aux aptitudes professionnelles ([L1222-2](https://code.travail.gouv.fr/code-du-travail/l1222-2)) |

Deux idées répandues ne sont pas reprises : « 70 % des transformations échouent »,
faute de preuve solide
([Hughes, 2011](https://doi.org/10.1080/14697017.2011.630506)), et « les plus âgés
résistent davantage », que 418 études ne confirment pas
([Ng et Feldman, 2012](https://doi.org/10.1111/peps.12003)).

**Guide d'entretien individuel.** La personne connaît les questions à l'avance et
relit les notes.

1. Qu'est-ce qui fonctionne bien aujourd'hui dans votre travail ?
2. Qu'est-ce qui vous inquiète ou vous gêne dans ce projet ?
3. Que souhaitez-vous apprendre ? Aimeriez-vous transmettre ce que vous savez ?
4. De quoi avez-vous besoin pour y arriver : du temps, de l'aide, un outil ?
5. À quelles dates serez-vous indisponible pendant ce jalon ? Le motif n'est pas
   demandé.

Aucune question ne porte sur la santé, la famille, l'âge ou la vie privée
([L1132-1](https://code.travail.gouv.fr/code-du-travail/l1132-1)). Si la personne en
parle d'elle-même, rien n'est noté. Cet échange ne remplace pas l'entretien de
parcours professionnel organisé par l'employeur
([L6315-1](https://code.travail.gouv.fr/code-du-travail/l6315-1)).

**Matrice des compétences et des souhaits (modèle vide).**

| Compétence | Personne | Niveau, de 0 à 3 | Souhaite progresser | Accepte de transmettre |
|---|---|---|---|---|
| Restore d'une base | À remplir | 0, 1, 2 ou 3 | Oui ou non | Oui ou non |
| Maintenance du pipeline | À remplir | 0, 1, 2 ou 3 | Oui ou non | Oui ou non |
| Service Python | À remplir | 0, 1, 2 ou 3 | Oui ou non | Oui ou non |

- Une compétence critique est couverte quand au moins deux personnes ont le
  niveau 2 ou 3 ; pour les tâches dont dépend la production, trois personnes à
  la fin de J4 (section 3.1). Si la personne et l'Expert DevOps ne donnent pas
  le même niveau, ils partent d'exemples de travail récents.

- La CNIL admet le suivi des compétences et des souhaits d'un salarié
  ([référentiel de gestion du personnel](https://www.cnil.fr/sites/cnil/files/atoms/files/referentiel_grh_novembre_2019_0.pdf)).
- Chacun est informé avant du but et de l'usage de la matrice
  ([L1222-3](https://code.travail.gouv.fr/code-du-travail/l1222-3)), et peut lire et
  corriger ses lignes.
- Seuls la personne, Diego et l'Expert DevOps y ont accès. Elle n'est pas rangée
  dans Git, et elle est supprimée à la fin de J4.

**Registre des risques humains.** Probabilité et gravité sont des estimations de
départ, revues avec Diego à la fin de chaque jalon.

| Risque | Probabilité | Gravité | Prévention | Réponse | Suivi par |
|---|---|---|---|---|---|
| Une compétence n'a aucun titulaire (services Python) | Avérée | Forte | Décision de la direction en J0 | Appui temporaire d'un prestataire, à chiffrer | Diego |
| Équipe surchargée en J0, J1 ou J2 | Forte | Forte | Charge relue chaque mois | Décaler une action, sans réduire les tests | Expert DevOps |
| Personne clé absente plusieurs semaines | Moyenne | Forte | Suppléant au niveau 2, rotation des tâches rares, test pendant les congés d'été | Le suppléant prend la main ; une action est décalée | Diego |
| Plusieurs absences en même temps, surtout en hiver | Moyenne | Moyenne | Un jour sur cinq libre par jalon, pas d'étape risquée en période d'absences | Seuls la production et les correctifs de sécurité continuent | Expert DevOps |
| Refus ou retrait d'une personne | Moyenne | Moyenne | Entretiens, volontariat | Les cinq réponses de la section 3.4 | Expert DevOps |
| Conflit entre Dev et Ops | Moyenne | Moyenne | Objectifs communs, charte d'équipe | Écoute, règle écrite, arbitrage | Diego |
| Relâchement après une urgence ou des congés | Moyenne | Moyenne | Démarrage au retour des congés | Point d'équipe court : objectif et procédures | Expert DevOps |
| Départ d'une personne clé | Faible | Forte | Deux personnes au moins par tâche critique, trois pour la production ; chiffre suivi chaque mois | Suppléant, passage de relais, recrutement ; comptes fermés et secrets changés le jour du départ | Diego |
| Absence de l'Expert DevOps | Faible | Forte | Feuille de route dans Git, suppléant | Le suppléant pilote ; les équipes gardent leurs responsabilités | Diego |
| Absence de Diego lors d'une décision | Moyenne | Moyenne | Maryam Karim désignée pour arbitrer | Maryam Karim arbitre ; l'Expert DevOps garde les décisions courantes | Maryam Karim |

Les situations plus rares, les scénarios et les réponses prévues sont en
annexe G.

Sources de cette annexe consultées le 21/12/2026.

### Annexe G. Scénarios et plans de réponse

Aucun projet ne se déroule exactement comme prévu. Cette annexe écrit à
l'avance des hypothèses et des réponses, pour ne pas improviser sous la
pression. Elle complète le registre des risques humains (annexe F) et la
continuité de service (document technique, section 5.6). La synthèse (G.1)
suffit pour la direction ; le reste sert de catalogue quand une situation se
présente. Les hypothèses sont revues à la fin de chaque jalon (G.11).

#### G.1 Synthèse

**Quatre scénarios pour le projet** (détail en G.3). Le plan de la section 4.4
correspond au scénario 3 : aucun budget supplémentaire en dehors du matériel de
backup (hypothèse de départ), et une équipe disponible au niveau prévu. Les
signes décrits en G.3, relus chaque mois, montrent si le projet glisse vers un
autre scénario.

| | Budget accordé | Aucun budget supplémentaire |
|---|---|---|
| **Équipe disponible** | 1. Le plan prévu, avec des formations externes si elles sont utiles | 3. Le plan prévu, avec des formations internes et gratuites |
| **Équipe sous tension** | 2. Le plan prévu, allégé par une aide extérieure ciblée | 4. Les besoins *Must have* d'abord ; J4 reporté plutôt qu'une équipe épuisée |

**Dix situations parmi les plus probables** (estimations de départ ; détail en
G.7).

| Situation | Réponse prévue | Décide |
|---|---|---|
| Congés d'été et de fin d'année | Dates demandées dès J0 ; une étape risquée seulement si deux personnes formées sont présentes ; suppléants testés en été | Expert DevOps |
| Épidémie d'hiver, plusieurs absences | Marge d'un jour sur cinq ; au-delà, seules la production et la sécurité continuent | Expert DevOps, puis Diego |
| Équipe au-dessus de 80 % de charge | Une action décalée ; les tests ne sont jamais réduits | Diego |
| Pic de GlossaLearn pendant une étape prévue | Travail en intégration ; release après le pic | Expert DevOps |
| Une personne clé ne souhaite pas transmettre | Plan B sans elle : documentation à partir de la configuration et du code, autre binôme, appui extérieur | Diego |
| Budget refusé | Formation en situation de travail, financement de l'opérateur de compétences (OPCO), ressources gratuites ; J4 reporté si besoin | Maryam Karim |
| Diego absent lors d'une décision | Maryam Karim arbitre | Maryam Karim |
| Départ d'une personne | Passage de relais ; comptes fermés et secrets changés le jour du départ | Diego |
| Coupure de courant ou panne de climatisation | Arrêt propre, puis redémarrage dans l'ordre écrit | Équipe plateforme |
| Consultation du comité social et économique | Préparée en J0 avec les ressources humaines | Diego |

#### G.2 Mode d'emploi

Chaque situation se lit en six colonnes : la situation, le premier signe, la
réponse prévue, un plan B, qui décide, et l'effet sur le calendrier. Quatre
règles valent partout :

1. **On planifie des disponibilités, pas des motifs.** Aucune donnée sur la
   santé, la famille ou la vie privée n'est demandée ni notée (G.13).
2. **Un plan B ne dépend jamais de la personne qui ne peut pas ou ne souhaite
   pas.** Personne n'est contraint : le travail passe par un autre chemin.
3. **Ni récompense ni sanction comme levier** (section 3.4).
4. **Chaque niveau décide dans sa limite**, et la décision remonte au-delà
   (G.12).

Les situations sont regroupées en six familles, propres à ce projet. C'est la
démarche du guide de plan de continuité d'activité du Secrétariat général de
la défense et de la sécurité nationale : identifier les risques « de toutes
natures », puis les regrouper par scénarios
([SGDSN, 2013](https://armement.defense.gouv.fr/sites/default/files/2022-04/20130612_NP_SGDSN_guide_pca.pdf)).

#### G.3 Quatre scénarios pour le projet

La méthode vient de la boîte à outils de prospective du gouvernement
britannique
([Futures Toolkit](https://www.gov.uk/government/publications/futures-toolkit-for-policy-makers-and-analysts/the-futures-toolkit-html)) :
retenir deux incertitudes à la fois fortes et importantes pour le projet,
indépendantes l'une de l'autre, puis croiser leurs valeurs. On obtient quatre
scénarios contrastés. La méthode est conçue pour le long terme ; elle est
appliquée ici à un projet d'un an.

- **La disponibilité de l'équipe.** Le rapport annuel montre une forte
  pression (G.4), mais personne ne l'a encore mesurée.
- **Le budget pour des achats et de l'aide extérieure** : formations externes,
  prestataire, serveur supplémentaire. La direction ne l'a pas encore décidé.
  Le matériel de backup reste indispensable dans les quatre scénarios.

Deux autres incertitudes ne servent pas d'axes : le soutien de la direction,
qui a commandé cette étude, et l'ampleur réelle du travail, déjà couverte par
la fourchette de 410 à 955 j (section 4.4).

| Scénario | Périmètre | Calendrier | Formation | Aide extérieure |
|---|---|---|---|---|
| 1. Équipe disponible, budget accordé | Tout le plan | 12 mois | Ateliers internes ; formations externes si elles sont utiles | Ponctuelle |
| 2. Équipe sous tension, budget accordé | Tout le plan | 12 mois ; J4 décalé si la charge reste au-dessus de 80 % | Ateliers internes d'abord | Sur une tâche précise, pour soulager l'équipe |
| 3. Équipe disponible, aucun budget supplémentaire | Tout le plan : c'est le plan de la section 4.4 | 12 mois | Ateliers internes, formation en situation de travail, ressources gratuites, OPCO (G.10) | Aucune |
| 4. Équipe sous tension, aucun budget supplémentaire | Besoins *Must have* d'abord (276 j) | Allongé : J4 reporté | Comme le scénario 3 | Aucune |

Passer au scénario 4 change les priorités : Maryam Karim le décide, sur
proposition de Diego (section 3.3).

**Les signes qui montrent dans quel scénario on se trouve**, relus à la revue
mensuelle :

- une équipe au-dessus de 80 % de charge deux mois de suite ;
- des retards répétés ou des ateliers manqués ;
- des interventions fréquentes hors des heures ouvrées ;
- la réponse de la direction sur chaque achat (document technique,
  section 4.3).

#### G.4 L'équipe est-elle sous tension ?

Le rapport annuel ne mesure pas le stress. Il montre en revanche plusieurs
facteurs de risques psychosociaux, rangés ici selon les six familles de
l'[INRS](https://www.inrs.fr/risques/psychosociaux/facteurs-risques.html). Ce
sont des hypothèses à vérifier en entretien, pas un diagnostic.

| Famille (INRS) | Ce que montre le rapport annuel | Ce que fait le projet |
|---|---|---|
| Intensité et temps de travail | Déploiements de 8 h au lieu des 2 h prévues ; 10 bugs critiques découverts après le dernier déploiement (p. 6) | Automatiser d'abord ce qui retire du travail manuel ; 80 % de charge au plus |
| Manque d'autonomie | Approbation de cinq personnes, qui ajoute 24 h en moyenne (p. 9) | Une revue par un pair et un pipeline vert (QW1) ; un référent Ops en plus pour un changement à risque (section 3.3) |
| Rapports sociaux dégradés | Erreurs de communication entre équipes : 4 h de retard en plus (p. 6) | Équipes produit avec Dev et Ops, canal commun, post-mortem sans recherche de coupable |
| Insécurité de la situation de travail | Le projet automatise des tâches des Ops (étapes S08 à S11 du rapport d'analyse) | Annoncer tôt qu'aucun poste n'est supprimé ; rôles proposés aux volontaires |
| Exigences émotionnelles | Non documenté | À écouter en entretien |
| Conflits de valeurs | Non documenté | À écouter en entretien |

Le projet crée lui-même une part de cette insécurité : l'INRS range dans cette
famille la peur de perdre son emploi et les changements non maîtrisés. D'où
l'annonce, dès la présentation aux équipes, qu'aucun poste n'est supprimé.

**Si l'équipe n'est pas sous tension**, le risque change : l'urgence peut ne
pas être perçue. On insiste alors sur la première étape d'ADKAR, *Awareness*,
avec les chiffres du rapport (section 3.4).

#### G.5 Quatre profils, selon la compétence et l'envie

Pour chaque compétence, la matrice de la section 3.4 répond à deux questions :
la personne sait-elle faire seule, et souhaite-t-elle apprendre ou transmettre ?
La matrice « compétence et envie » de Max Landsberg croise ces deux questions
([Mind Tools](https://www.mindtools.com/a4uva7f/the-skillwill-matrix/)) ; la
grille ci-dessous l'adapte au but du projet : transmettre, et ne dépendre de
personne. Un profil décrit une situation, pour une compétence et à un moment
donnés : ce n'est jamais une étiquette posée sur une personne.

| | Souhaite apprendre ou transmettre | Ne le souhaite pas, ou pas maintenant |
|---|---|---|
| **Sait faire seule (niveau 2 ou 3)** | Transmettre : binôme, rotation des tâches rares, atelier si la personne le souhaite | Respecter et sécuriser : une autre personne est formée à partir de la configuration, du code et des scripts, par une formation ou un appui extérieur |
| **Pas encore (niveau 0 ou 1)** | Former en premier : les personnes curieuses, qui posent des questions, passent d'abord, puis aident les autres si elles le souhaitent | Comprendre : chercher la cause en entretien (charge, crainte, intérêt) ; proposer sans imposer ; en reparler au jalon suivant |

**Savoir faire n'est pas savoir expliquer.** Une personne experte et volontaire
peut avoir du mal à transmettre ce qui lui paraît évident. On sépare alors
faire et expliquer :

1. la personne experte montre la tâche sur un cas réel ;
2. la personne qui apprend rédige la procédure ;
3. la personne experte la relit et la corrige ;
4. l'Expert DevOps anime les temps de recul : ce qui était attendu, ce qui
   s'est passé, ce qui change ;
5. une troisième personne teste la procédure, comme toute procédure critique
   (section 3.1).

Ce découpage suit le cadre légal de la formation en situation de travail : un
formateur désigné à l'avance, des temps de recul et une évaluation (G.10). Une
courte formation de formateur peut aussi être proposée à la personne experte.

#### G.6 Personne par personne

Cette table part de l'organigramme : rôle et niveau de métier, en anglais comme
dans la source. Le niveau est celui du métier, pas le niveau en DevOps. Rien
n'y est dit de l'envie ni des disponibilités de chacun : les colonnes « Si
d'accord » et « Sinon » sont des hypothèses, confirmées ou corrigées en
entretien (annexe F).

| Personne | Rôle et niveau | Ce qui est proposé | Si d'accord | Sinon |
|---|---|---|---|---|
| Maryam Karim | CTO | Soutenir la démarche ; protéger le temps réservé ; arbitrer en l'absence de Diego | Plan prévu | Si les priorités changent : décision écrite, besoins *Must have* d'abord, J4 reporté |
| Diego | Responsable infrastructure | Arbitrer, valider les jalons, décider d'un décalage | Plan prévu | Pendant une absence, Maryam Karim arbitre ; l'Expert DevOps garde les décisions courantes |
| Expert DevOps | Rôle nouveau | Piloter, former, suivre les indicateurs | Plan prévu | Pendant une absence, le suppléant de l'équipe plateforme pilote ; la feuille de route est dans Git |
| Product Owners | Rôle cité, absent de l'organigramme | Un par produit, à nommer : fixer les priorités du produit | Priorités claires à chaque jalon | Diego fixe les priorités en attendant, au risque de ralentir |
| Léa | UX Designer, beginner | Apprendre l'accessibilité avant l'audit de J3 | Formation en premier, puis binôme sur l'audit commenté | Formation commune de J3 seulement |
| Elise | UX Designer, confirmed | Porter l'accessibilité de GlossaLearn ; relire l'UX de GlossaFlow pendant une absence | Anime l'audit commenté | Audit par un prestataire si un budget est ouvert, sinon par l'équipe, avec axe-core |
| Ahmed | Backend Developer, expert | Transmettre le backend de GlossaLearn en binôme ; appui aux autres équipes | Binôme avec Clara ; l'Expert DevOps anime les temps de recul | Clara apprend à partir du code et des tests, par une formation ou un appui extérieur ; rien de plus n'est demandé à Ahmed |
| Clara | Backend Developer, confirmed | Suppléer Ahmed : seule personne backend confirmed de l'équipe (section 3.1) | Niveau 2 visé à la fin de J2 | Thomas, avec un accompagnement plus long, ou un appui extérieur |
| Thomas | Backend Developer, beginner | Tests automatisés en J1, puis pipeline | Formation dans le premier groupe ; troisième personne pour la release du backend à la fin de J4 | Ateliers communs ; aucun rôle critique |
| Marc | Frontend Developer, confirmed | Mener la migration du pilote avec l'équipe plateforme | Binôme avec Sophie | Sophie la mène, avec l'Expert DevOps |
| Sophie | Frontend Developer, confirmed | Suppléer la release et le rollback de l'interface | Releases à tour de rôle avec Marc | Lucas ou Pierre, en binôme, si l'une de ces personnes est volontaire |
| Lucas et Pierre | Frontend Developers, beginner | Tests de l'interface en J1, puis release | L'une des deux personnes devient la troisième pour la release de l'interface à la fin de J4 | Ateliers communs ; aucun rôle critique |
| Sarah | UX Designer, confirmed | Porter l'accessibilité de GlossaFlow | Formation de J3, puis audit commenté | Règles d'accessibilité écrites dans les critères d'acceptation ; Elise relit pendant une absence, si ce rôle lui convient |
| Rami | Backend Developer, confirmed | Transmettre le backend de GlossaFlow à Anis | Formation en situation de travail ; niveau 2 visé pour Anis à la fin de J2, sur les tâches courantes | Anis apprend à partir du code, par une formation ; appui extérieur ponctuel si la direction l'accepte |
| Anis | Backend Developer, beginner | Suppléer Rami sur les tâches courantes : déployer, restaurer, lire une alerte (section 3.1) | Binôme avec Rami | Tâches d'exploitation confiées au référent Ops de GlossaFlow ; pour le code, appui extérieur à chiffrer |
| Leila | Frontend Developer, confirmed | Transmettre l'interface de GlossaFlow à Julien | Binôme avec Julien | Julien apprend à partir du code, par une formation |
| Julien | Frontend Developer, beginner | Suppléer Leila sur les tâches courantes | Binôme avec Leila | Tâches d'exploitation confiées au référent Ops ; appui extérieur ponctuel |
| Khaled et Nadia | Integration Engineers, confirmed | Rejoindre l'équipe plateforme ; selon leurs souhaits, l'une des deux personnes supplée Mathieu (serveurs, backups, restore), l'autre prend le rôle de référent sécurité | Tâches rares faites à tour de rôle avec Mathieu ; formation aux failles courantes | Si une personne refuse, l'autre ; si les deux refusent, formation externe ou appui extérieur pour la sécurité |
| Mathieu | Production Engineer, expert | Rejoindre l'équipe plateforme ; transmettre serveurs, backups et restore | Binôme, rotation, formation en situation de travail | Missions actuelles gardées ; l'équipe plateforme documente les serveurs à partir de leur configuration et des scripts existants, avec une formation ou un appui extérieur si besoin |
| David et Olivia | Production Engineers, confirmed | Devenir référents Ops, un par équipe produit, selon leurs souhaits | Chaque personne rejoint une équipe produit ; les deux se suppléent | Un seul référent pour les deux produits pendant un temps, avec l'appui de l'équipe plateforme |
| Les cinq personnes qui approuvent aujourd'hui | Non nommées dans les sources | Passer à la revue par un pair et au pipeline vert (QW1) ; relire les changements à risque | Revue unique dès J0 | Décision de la direction (section 6) ; une approbation gardée pendant un essai pour les changements à risque |
| Services Python | Aucun titulaire | Former une personne volontaire ou recruter (décision de J0) | Formation et binôme | Appui extérieur temporaire, à chiffrer, puis recrutement |

#### G.7 Catalogue des situations

Les situations sont rangées en six familles. La colonne « Calendrier » donne
l'effet attendu sur le planning.

**Volonté et compétences.**

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Une personne experte ne souhaite pas transmettre | Refus en entretien, binôme repoussé | Écouter la raison ; alléger ; proposer un autre format | Documentation écrite à partir de la configuration, du code et des scripts ; formation ou appui extérieur | Diego | Le suppléant atteint le niveau 2 plus tard |
| Une personne experte accepte, mais l'explication ne passe pas | La personne qui apprend reste au niveau 1 | Séparer faire et expliquer (G.5) | Formation externe pour la personne qui apprend | Expert DevOps | Aucun |
| Une personne curieuse pose beaucoup de questions | Questions en atelier, demandes d'accès | La former en premier, si elle le souhaite ; elle aide ensuite les autres | — | Expert DevOps | Gain possible |
| Une personne demande à changer d'équipe ou de rôle | Demande en entretien | Étude avec Diego et les ressources humaines ; passage de relais avant le changement | Changement à la fin du jalon en cours | Diego | Un jalon au plus |
| Les Ops craignent pour leur poste | Questions sur l'avenir, retrait | Redire qu'aucun poste n'est supprimé ; montrer les nouveaux rôles ; associer les Ops aux règles du pipeline | — | Diego | Aucun |
| Un refus persiste après les cinq réponses de la section 3.4 | Même blocage à deux jalons de suite | Arbitrage de Diego seulement si la sécurité, la loi ou les données des clients sont en jeu | Le travail passe par une autre personne ou un autre format ; aucune sanction | Diego | Une action décalée |
| Une personne en stage est proposée comme suppléante | Proposition en J0 | Refus : un stage ne tient pas un poste permanent et ne remplace pas une absence (G.10) | Suppléant choisi parmi les salariés | Diego | Aucun |
| Une personne annonce son départ | Démission ou fin de contrat | Passage de relais pendant le préavis ; comptes fermés et secrets changés le jour du départ (G.10) | Suppléant ; recrutement | Diego | Selon le rôle |
| Une personne demande que ses nouvelles compétences soient reconnues | Demande en entretien | Compétences notées dans la matrice ; sujet porté à l'entretien de parcours professionnel ; salaire et poste relèvent de Diego et des ressources humaines | — | Diego et ressources humaines | Aucun |
| Une nouvelle personne arrive | Recrutement confirmé | Le README du pipeline et les procédures servent de point de départ ; une personne référente pendant le premier mois | — | Expert DevOps | Aucun |

**Disponibilités.**

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Congés d'été et de fin d'année | Dates données en entretien | Une étape risquée seulement si deux personnes formées sont présentes ; test des suppléants en été (section 3.1) | Action décalée après la période | Expert DevOps | Prévu en G.8 |
| Vacances scolaires d'hiver, de printemps et de la Toussaint | Calendrier officiel | Même règle : deux personnes formées présentes la semaine d'une opération et la suivante | Action décalée | Expert DevOps | Prévu en G.8 |
| Épidémie d'hiver : plusieurs absences en même temps | Absences signalées dans la semaine | Marge d'un jour sur cinq ; si besoin, seules la production et les correctifs de sécurité continuent | Jalon décalé | Expert DevOps, puis Diego | Une à deux semaines (hypothèse) |
| Pandémie : absences nombreuses et locaux fermés | Consignes des autorités | Télétravail pour la continuité de l'activité (G.10) ; seules la production et la sécurité continuent | Projet suspendu, puis reprogrammé | Maryam Karim | Selon la durée |
| Absence longue et imprévue d'une personne clé | Absence au-delà d'une semaine ; le motif n'est pas demandé | Le suppléant prend la main ; une action est décalée | Appui extérieur ponctuel | Diego | Une action décalée |
| Absence longue annoncée à l'avance | Dates données par la personne | Passage de relais avant le départ ; procédure relue par le suppléant | — | Expert DevOps | Aucun |
| Diego absent lors d'une décision | Absence connue ou imprévue | Maryam Karim arbitre ; l'Expert DevOps garde les décisions courantes | — | Maryam Karim | Aucun |
| Expert DevOps absent | Absence | Le suppléant de l'équipe plateforme pilote | Diego reprend le suivi | Diego | Aucun à court terme |
| Product Owner non nommé | Aucun nom à la fin de J0 | Diego fixe les priorités en attendant | — | Maryam Karim | Risque de retard |
| Locaux inaccessibles quelques jours : neige, crue, transports | Alerte météo, transports perturbés | Télétravail si l'accès à distance le permet | Opérations reportées | Diego | Quelques jours |

**Charge et climat de l'équipe.**

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Une équipe dépasse 80 % de charge | Revue mensuelle, deux mois de suite | Décaler une action ; ne jamais réduire les tests | Scénario 4 : besoins *Must have* d'abord, J4 reporté | Diego ; Maryam Karim pour le plan B | Une action décalée |
| Un incident majeur mobilise toute l'équipe | Alerte, post-mortem | Le projet s'arrête pendant l'incident, puis reprend | Jalon reprogrammé | Diego | La durée de l'incident |
| Campagne promotionnelle : forte charge pour les serveurs et l'équipe | Calendrier du marketing | Le marketing partage son calendrier ; aucune étape risquée pendant une campagne. Lors d'une campagne récente, une panne a duré 2 h (rapport annuel, p. 4) | Priorités arbitrées | Maryam Karim | Une action décalée |
| Conflit répété entre deux personnes, ou entre Dev et Ops | Désaccords en réunion, tickets bloqués | Écouter chacun, puis ensemble ; écrire la règle retenue | Arbitrage | Diego | Aucun |
| Une personne semble épuisée | Retards, retrait, travail fréquent tard le soir | Alléger, en parler ; orienter vers Diego, les ressources humaines ou le médecin du travail (section 3.4) | L'Expert DevOps prend une part des tâches | Expert DevOps, puis Diego | Une action décalée |
| Relâchement après les congés ou une urgence | Retour des anciennes pratiques | Point d'équipe court : objectif et procédures | — | Expert DevOps | Aucun |
| L'équipe ne perçoit pas l'urgence | Participation faible, peu de questions | Reprendre l'étape *Awareness* d'ADKAR avec les chiffres du rapport | — | Expert DevOps | Aucun |

**Formation.**

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Formation externe refusée : budget, priorité | Réponse de la direction | Ateliers internes, formation en situation de travail, ressources gratuites (G.10) | Financement demandé à l'OPCO, si l'entreprise y a droit | Maryam Karim | Aucun |
| Formation de plusieurs jours dans un centre | Inscription | Planifiée comme une absence, car c'est du temps de travail ; jamais deux personnes d'un même rôle critique en même temps | Formation à distance | Expert DevOps | Jours à ajouter à la charge (section 3.4) |
| Formation suivie, mais pas appliquée | Niveau 3 de Kirkpatrick (section 3.4) | Binôme sur un cas réel juste après la formation | Autre format | Expert DevOps | Aucun |
| Un seul organisme de formation proposé | Un seul devis | Comparer au moins deux organismes ; ressources gratuites d'abord | — | Diego | Aucun |
| La personne qui anime un atelier est absente | Absence | Supports écrits ou vidéo ; autre personne pour animer | Atelier reporté | Expert DevOps | Une semaine (hypothèse) |
| Services Python sans titulaire | Décision non prise en J0 | Former une personne volontaire ou recruter | Appui extérieur temporaire | Maryam Karim | Risque dès J1 |

**Budget, fournisseurs et règles.**

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Aucun budget supplémentaire (hypothèse de départ) | Réponse de la direction en J0 | Scénario 3 ou 4 (G.3) ; outils gratuits ; formations internes | — | Maryam Karim | Selon le scénario |
| Budget réduit en cours d'année | Décision de la direction | Besoins *Must have* d'abord | J4 reporté | Maryam Karim | J4 reporté |
| Matériel de backup refusé | Réponse de la direction | La direction accepte par écrit le risque de perte des données | Backups gardés sur les serveurs existants, sans copie hors ligne | Maryam Karim | Aucun |
| Matériel livré en retard | Date de livraison | Commande dès J0 ; J1 commence par le monitoring | J1 allongé | Diego | Quelques semaines |
| Un fournisseur unique fait défaut : hébergeur, opérateur Internet, prestataire | Incident, retard, fin de contrat | Une solution de remplacement repérée pour chacun ; jamais un seul prestataire pour l'aide ou la formation | Changement de fournisseur | Diego | Selon le cas |
| Un outil change de licence ou de prix | Annonce de l'éditeur | Outils relus chaque trimestre (section 5.4) | Changement d'outil | Diego | Selon le cas |
| Consultation du comité social et économique nécessaire | Entreprise d'au moins 50 salariés | Préparée en J0 avec les ressources humaines (G.10) | Premiers changements de J1 reportés | Diego | Un mois, deux avec un expert |

**Locaux et continuité** (détail en G.9).

| Situation | Premier signe | Réponse prévue | Plan B | Décide | Calendrier |
|---|---|---|---|---|---|
| Coupure de courant | Alerte de l'onduleur, s'il y en a un (G.9) | Arrêt propre avant la fin de son autonomie ; redémarrage dans l'ordre écrit (document technique, section 5.6) | Restore si une base est abîmée | Équipe plateforme | Aucun |
| Risque de coupures organisées en hiver | Signal [Ecowatt](https://www.monecowatt.fr/) de RTE : système électrique « très tendu » | Aucune opération risquée ce jour-là ; onduleur vérifié | — | Expert DevOps | Un jour |
| Panne de climatisation, canicule | Alerte de température | Arrêt des services non essentiels ; réparation | Arrêt complet et propre | Équipe plateforme | Quelques jours |
| Fuite d'eau ou inondation | Détecteur d'eau, alerte météo | Couper l'électricité de la salle si c'est sans danger ; prévenir les secours | Reconstruction ailleurs (G.9) | Diego | À mesurer lors de l'exercice annuel |
| Incendie | Détecteur de fumée | Évacuation, pompiers, puis reconstruction ailleurs (G.9) | Restore depuis la copie hors ligne | Maryam Karim | À mesurer lors de l'exercice annuel |
| Panne de l'accès Internet | Alerte de disponibilité | Opérateur prévenu ; clients informés | Second accès, à chiffrer | Diego | Quelques heures |
| Accès à distance saturé pendant un télétravail général | Connexions refusées | Capacité suivie par le monitoring dès J1 ; priorité aux personnes d'on-call | Présence sur site par roulement | Diego | Quelques jours |
| Ransomware, panne de GitLab | Alertes | Procédures du document technique (section 5.6 et annexe D) | — | Diego | Selon le cas |

#### G.8 Calendrier réel : exemple avec un départ en janvier 2027

Hypothèses : la direction valide la proposition en décembre 2026, et le mois 1
est janvier 2027 ; GlossaPro est en zone A. Les documents de GlossaPro ne
donnent pas la ville du siège (section 6) : toute l'Auvergne-Rhône-Alpes, par
exemple, est en zone A. Pour les vacances, la seconde date est celle du retour
en classe. Sources officielles :
[vacances scolaires](https://data.education.gouv.fr/explore/dataset/fr-en-calendrier-scolaire/),
[jours fériés](https://calendrier.api.gouv.fr/jours-feries/metropole/2027.json),
[examens 2027](https://www.education.gouv.fr/reussir-au-lycee/baccalaureat-brevet-cap-parcoursup-le-calendrier-2027-341384).

| Mois | Jalon | Jours ouvrés | Vacances scolaires | Jours fériés et examens | Ce que prévoit le plan |
|---|---|---|---|---|---|
| Janvier | J0 | 20 | Fin des vacances de Noël, retour le 4 | 1er janvier | Démarrage au retour des congés ; la marge couvre les épidémies d'hiver |
| Février | J1 | 20 | Zone A : 13 février au 1er mars ; toutes zones : 6 février au 8 mars | — | Tests de restore hors des semaines de vacances |
| Mars | J1 | 22 | Zone B : retour le 8 | Lundi de Pâques, le 29 | — |
| Avril | J2 | 22 | Zone A : 10 au 26 avril ; toutes zones : 3 avril au 3 mai | — | Ansible et intégration ; aucun changement risqué en production pendant les vacances |
| Mai | J2 | 19 | Pont de l'Ascension, vendredi 7 | Ascension le 6, lundi de Pentecôte le 17 ; préparation des examens | Le pilote migre et se teste en intégration |
| Juin | J2 | 22 | — | Philosophie le 14, spécialités du 16 au 18, brevet en fin de mois | Première release du pilote avec GitLab CI après les épreuves écrites ; GlossaFlow commence en intégration |
| Juillet | J2 | 21 | Été, dès le 3 | 14 juillet | GlossaFlow en production ; les deux services de GlossaLearn à partir du 12, si deux personnes formées sont présentes |
| Août | J3 | 22 | Été | 15 août, un dimanche | Test des suppléants pendant les congés ; composants doublés préparés hors production ; aucun arrêt d'outil |
| Septembre | J3 | 22 | Rentrée le 2 | — | Arrêt de Jenkins et d'Artifactory |
| Octobre | J3 | 21 | Toussaint, dès le 23 | — | Bascules des bases doublées terminées avant le 23 |
| Novembre | J4 | 20 | Retour le 8 | 1er et 11 novembre | OpenBao ; secrets migrés après le retour du 8 |
| Décembre | J4 | 23 | Noël, dès le 18 | 25 décembre, un samedi | OpenTofu en production avant le 17 ; ensuite documentation et bilan, sans changement en production |

**Autres zones.** La Toussaint, Noël et l'été sont communs aux trois zones.
L'hiver et le printemps sont décalés d'une semaine d'une zone à l'autre : si
des personnes prennent leurs congés selon une autre zone, la période à
surveiller dure environ quatre semaines au lieu de deux. Les dates d'absence
données en entretien suffisent.

**Pics d'activité.** Pour GlossaLearn, la préparation des examens fait monter
le temps de réponse à 30 secondes, pour 5 visées (rapport annuel, p. 3). Elle
tombe probablement en mai et juin : hypothèse à confirmer avec le trafic
mesuré dès J1. Le calendrier des campagnes promotionnelles est demandé au
marketing.

**Contrôle de charge avec ce calendrier.** 2027 compte 254 jours ouvrés. Avec
25 jours de congés par personne, posés en trois semaines l'été, une à Noël et
une en hiver ou au printemps (hypothèse), la règle des 80 % donne les
résultats ci-dessous. Calcul : pour chaque jalon, jours ouvrés moins congés,
multipliés par la part de temps de chaque équipe (section 4.4). Trois semaines
de suite respectent la règle d'une fraction d'au moins 12 jours ouvrables
([L3141-19](https://code.travail.gouv.fr/code-du-travail/l3141-19)).

| Congés d'été | Résultat |
|---|---|
| Partagés entre juillet et août | La règle tient partout ; au plus 79 %, pour l'équipe plateforme en J2 et en J4 |
| Toute l'équipe en juillet | J2 dépasse : 88 % pour l'équipe plateforme, 84 % pour les équipes produit. J2 finit environ une semaine plus tard ; la marge de J3 absorbe l'écart |
| Toute l'équipe en août | Les équipes produit atteignent 81 % en J3 ; la marge de J4 absorbe l'écart |

Dans les trois cas, J0, J1 et J4 restent sous 80 %. Le moment des départs
compte donc autant que leur durée : les dates sont demandées dès les
entretiens de J0.

#### G.9 Locaux et salle serveur

Le rapport annuel décrit 4 serveurs physiques, et la plupart des composants
critiques ne sont pas redondants (p. 4). Il ne dit pas où se trouvent ces
serveurs : c'est une question de J0 (section 6). Deux cas sont prévus.

**Si les serveurs sont dans une salle de l'entreprise.** La liste reprend la
fiche « Protéger les locaux » de la
[CNIL](https://www.cnil.fr/fr/securite-proteger-les-locaux), complétée de
bonnes pratiques. La norme européenne des datacenters,
[EN 50600](https://knowledge.bsigroup.com/products/information-technology-data-centre-facilities-and-infrastructures-general-concepts),
et son équivalent international,
l'[ISO/IEC 22237](https://www.iso.org/standard/78550.html), servent de repère :
bâtiment, alimentation électrique, température et humidité, sécurité,
exploitation.

| Point à vérifier | Risque couvert | Source |
|---|---|---|
| Exposition de l'adresse : inondation, remontée de nappe | Connaître le risque du site | [Géorisques](https://www.georisques.gouv.fr/) |
| Matériel surélevé ; salle hors sous-sol et sans canalisation d'eau au-dessus, si possible | Inondation, fuite | CNIL pour la surélévation ; le reste, bonne pratique |
| Détecteur d'eau et sonde de température reliés aux alertes | Être prévenu avant la panne | Bonne pratique |
| Climatisation entretenue, doublée si possible | Surchauffe, surtout en été | CNIL |
| Onduleur entretenu et testé ; arrêt propre et automatique des serveurs | Coupure de courant | CNIL pour l'onduleur ; l'arrêt automatique, bonne pratique |
| Détecteurs de fumée et moyens d'extinction, inspectés chaque année | Incendie | CNIL |
| Accès réservé ; liste des personnes autorisées, revue régulièrement | Intrusion, erreur de manipulation | CNIL |
| Copie hors ligne gardée sur un autre site (J1) | Perte de toute la salle | Document technique, section 5.6 |

**Si les serveurs sont chez un hébergeur.** Questions à lui poser : la norme
suivie par son datacenter (EN 50600 ou ISO/IEC 22237, ISO/IEC 27001), son plan
de continuité, les essais de son alimentation de secours et le niveau de
service prévu au contrat. La copie hors ligne de GlossaPro reste ailleurs que
chez lui. Le 10 mars 2021, un incendie a détruit le datacenter SBG2
d'OVHcloud à Strasbourg ; dans la nuit, le site est devenu inaccessible aux
équipes de l'hébergeur lui-même, pour raison de sécurité
([OVHcloud](https://community.ovhcloud.com/t/incendie-sur-notre-site-de-strasbourg/22111)).

**Si la salle est perdue.** Les serveurs sont reconstruits ailleurs, chez un
hébergeur ou dans le cloud : à la main avant J2, avec Ansible ensuite. Les
données viennent de la copie hors ligne. La durée réelle se mesure lors de
l'exercice annuel (document technique, section 5.6).

**Ce qui n'est pas proposé** : faire certifier la salle. Ce serait
disproportionné pour 4 serveurs ; la norme sert de liste de contrôle.

#### G.10 Cadre légal à préparer avec les ressources humaines

Plusieurs réponses de cette annexe dépendent du droit du travail. Elles se
préparent avec les ressources humaines dès J0. L'effectif de l'entreprise, qui
fixe certains seuils, est à confirmer (section 6).

| Sujet | Ce que dit le texte | Ce que fait le projet |
|---|---|---|
| Comité social et économique (CSE) | Dans les entreprises d'au moins 50 salariés, il est informé et consulté sur l'introduction de nouvelles technologies ([L2312-8](https://code.travail.gouv.fr/code-du-travail/l2312-8)) ; sans accord, il est réputé avoir rendu son avis au bout d'un mois, deux avec un expert ([R2312-6](https://code.travail.gouv.fr/code-du-travail/r2312-6)) | Consultation préparée en J0, pour ne pas retarder J1 |
| Astreinte | Mise en place par un accord collectif ou, à défaut, par l'employeur après avis du CSE ; compensation financière ou en repos ; sans accord, chaque personne connaît son planning quinze jours à l'avance ([L3121-9](https://code.travail.gouv.fr/code-du-travail/l3121-9), [L3121-11](https://code.travail.gouv.fr/code-du-travail/l3121-11), [L3121-12](https://code.travail.gouv.fr/code-du-travail/l3121-12)) | On-call aux heures ouvrées au départ (section 3.3) ; au-delà, avec les ressources humaines |
| Droit à la déconnexion | Modalités fixées par un accord ou, à défaut, par une charte de l'employeur, après avis du CSE ([L2242-17](https://code.travail.gouv.fr/code-du-travail/l2242-17)) | Alertmanager n'envoie pas les alertes non urgentes hors des heures ouvrées (réglages [`time_intervals` et `mute_time_intervals`](https://prometheus.io/docs/alerting/latest/configuration/)) ; les alertes critiques ne vont qu'à la personne d'astreinte, s'il y en a une |
| Télétravail exceptionnel | En cas de circonstances exceptionnelles, notamment une menace d'épidémie, il peut être mis en place comme un aménagement du poste, pour la continuité de l'activité et la protection des salariés ([L1222-11](https://code.travail.gouv.fr/code-du-travail/l1222-11)) | Capacité de l'accès à distance suivie dès J1 |
| Formation | En principe, temps de travail effectif, avec maintien du salaire ([L6321-2](https://code.travail.gouv.fr/code-du-travail/l6321-2), [L6321-6](https://code.travail.gouv.fr/code-du-travail/l6321-6)) | Planifiée comme une absence, en jours de travail |
| Formation en situation de travail (AFEST) | Action de formation à part entière ([L6313-2](https://code.travail.gouv.fr/code-du-travail/l6313-2)), avec une analyse du travail, un formateur désigné à l'avance, des temps de recul et des évaluations ([D6313-3-2](https://code.travail.gouv.fr/code-du-travail/d6313-3-2)) | Les binômes suivent ce cadre (G.5) |
| Opérateur de compétences (OPCO) | Pour les entreprises de moins de 50 salariés, il peut financer le coût de la formation, le salaire et les frais annexes ([L6332-17](https://code.travail.gouv.fr/code-du-travail/l6332-17)) | Demande faite avant toute formation externe |
| Entretien de parcours professionnel | Dans l'année qui suit l'embauche, puis tous les quatre ans ([L6315-1](https://code.travail.gouv.fr/code-du-travail/l6315-1)) | Les compétences acquises y sont abordées |
| Congés | Ordre des départs fixé par l'employeur ([L3141-16](https://code.travail.gouv.fr/code-du-travail/l3141-16)) ; une fraction d'au moins 12 jours ouvrables continus ([L3141-19](https://code.travail.gouv.fr/code-du-travail/l3141-19)) | Le projet reçoit les dates, jamais les motifs |
| Stage | Une convention de stage ne peut servir ni à tenir un poste permanent ni à remplacer un salarié absent ([Code de l'éducation, L124-7, copie de l'OPPBTP](https://content.preventionbtp.fr/pdf/droit_de_la_prevention/article-l124-7-du-code-de-l-education.pdf)) | Les suppléants sont des salariés |
| Arrivées et départs | Oublier de supprimer les comptes des personnes parties ou qui ont changé de poste est une erreur à éviter ([CNIL](https://www.cnil.fr/fr/securite-gerer-les-habilitations)) | Comptes fermés et secrets changés le jour du départ ; README du pipeline pour une arrivée |

#### G.11 Tester le plan lui-même

Un plan jamais testé reste une intention. Quatre essais sont prévus :

- **Pre-mortem**, avant J0. On suppose que le projet a échoué au bout d'un an,
  et chacun écrit pourquoi ; les nouvelles causes entrent dans le registre des
  risques
  ([Klein, Harvard Business Review, 2007](https://hbr.org/2007/09/performing-a-project-premortem)).
  Il prolonge la présentation de la démarche aux équipes, prévue avant J0
  (section 4.4, « équipes informées ») : environ une heure (hypothèse), hors
  des 546 j.
- **Stress test du plan**, à la fin de chaque jalon. L'Expert DevOps et Diego
  confrontent le plan aux quatre scénarios de G.3, pour voir s'il tient, et
  décident ce qui change. La boîte à outils britannique déjà citée (G.3)
  propose cette méthode pour tester une politique, une stratégie ou un projet
  ([fiche d'animation](https://www.gov.uk/government/publications/policy-stress-testing-facilitation-worksheet)).
- **Test des suppléants** pendant les congés d'été (section 3.1).
- **Exercice annuel** (document technique, section 5.6) : un scénario différent
  chaque année, par exemple un ransomware, puis la perte de la salle serveur.

**Les bonnes surprises aussi.** Un risque peut être positif : c'est une
opportunité
([manuel fondé sur le PMBOK 6](https://pressbooks.ulib.csuohio.edu/projectmanagement2ndedition/chapter/10-1-project-risk/)).
Les réponses sont prévues d'avance :

- **de l'avance sur le calendrier** : la marge est gardée pour les imprévus ;
  avancer une tâche d'un jalon suivant relève de Diego (G.12) ;
- **une personne volontaire et motivée** : formation en premier, puis appui
  aux autres si elle le souhaite ;
- **un financement obtenu**, par exemple de l'OPCO : il va d'abord aux rôles
  critiques ;
- **un outil plus simple que prévu** : le temps gagné revient au travail
  habituel des équipes, comme un jour de marge non utilisé (section 4.4).

#### G.12 Qui décide quoi en cas d'imprévu

Chaque niveau décide dans sa limite. La décision remonte dès qu'un dépassement
est prévu, sans attendre qu'il ait eu lieu : c'est la gestion par exception de
PRINCE2, une méthode britannique de gestion de projet
([Knowledge Train](https://www.knowledgetrain.co.uk/project-management/exception-management)).

| Qui | Décide | Limite |
|---|---|---|
| Expert DevOps | Utiliser la marge ; déplacer une action à l'intérieur d'un jalon | La date de fin du jalon et le périmètre ne changent pas |
| Diego | Décaler un jalon ; réduire ou avancer une action ; accepter un risque courant | Le budget, les priorités et les objectifs ne changent pas |
| Maryam Karim | Budget, priorités, périmètre et objectifs ; acceptation écrite d'un risque majeur | Arbitre aussi en l'absence de Diego |

#### G.13 Ce que cette annexe ne fait pas

- **Aucune donnée personnelle sensible** : ni santé, ni famille, ni vie
  privée, ni profil psychologique
  ([L1132-1](https://code.travail.gouv.fr/code-du-travail/l1132-1),
  [L1222-2](https://code.travail.gouv.fr/code-du-travail/l1222-2)). Quand
  l'employeur tient compte de la situation de famille pour l'ordre des congés,
  c'est le rôle des ressources humaines : le projet ne reçoit que les dates.
- **Aucune sanction** et aucun classement des personnes.
- **Écartés** :
  - la certification de la salle (EN 50600) ou de la continuité d'activité
    (ISO 22301) : disproportionnée pour 4 serveurs ;
  - un questionnaire anonyme sur le climat de l'équipe : dans des équipes de
    quelques personnes, une réponse se devine ; les entretiens et la charge
    mesurée suffisent ;
  - une simulation de Monte-Carlo du calendrier : longue à expliquer, pour un
    gain faible tant que les estimations restent aussi incertaines.
- **Limite.** Ce catalogue ne sera jamais complet. Ce qui protège vraiment,
  c'est la méthode : des signes d'alerte, une marge, des règles de décision,
  une revue à chaque jalon et des exercices.

Sources de cette annexe consultées le 22/12/2026.
