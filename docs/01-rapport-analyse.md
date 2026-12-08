# Rapport d'analyse

GlossaPro — transformation DevOps · Brouillon

## 1. Introduction

<!-- Consigne du modèle : présenter le contexte du projet et les objectifs
de ce rapport ; décrire brièvement le périmètre analysé, les parties
prenantes concernées, et ce que ce document apporte comme éclairage pour la
suite de la transformation DevOps. À rédiger en dernier. -->

## 2. Analyse de l'existant

<!-- Consigne du modèle : évaluation structurée des processus et pratiques
DevOps actuels ; pour chaque domaine : forces, points faibles, risques.
Axes : processus CI/CD (outillage, fréquence des déploiements, taux
d'erreur) ; organisation des équipes (coordination Dev / Ops, silos) ;
stack technologique ; pratiques de sécurité et de gestion des données ;
cartographie du SI et état des dépendances entre composants. -->

### 2.1 Processus CI/CD : la chaîne de livraison actuelle

**Méthode.** Le processus de livraison a été analysé par une cartographie
de la chaîne de valeur (VSM, *Value Stream Mapping*), méthode issue du Lean
que DORA recommande pour améliorer la livraison logicielle
([guide DORA sur la cartographie de la chaîne de valeur](https://dora.dev/guides/value-stream-management/)).
Le schéma reprend les onze étapes du schéma organisationnel (S01 à S11) et
y ajoute les deux attentes chiffrées par le rapport annuel. Chaque case
indique l'acteur, le type d'étape (manuelle ou automatique) et son temps de
traitement, c'est-à-dire le temps pendant lequel quelqu'un, ou un outil,
travaille réellement.

```mermaid
flowchart TB
  subgraph DEV["1 · Développement et intégration continue"]
    direction LR
    S01["S01 · Product Owner<br/>Ticket Jira<br/>MANUEL · non chiffré"]
    S02["S02 · Développeur<br/>Code dans GitLab<br/>MANUEL · non chiffré"]
    S03["S03 · Développeur<br/>Prépare la release<br/>MANUEL · 1 h"]
    S04["S04 · Jenkins<br/>Build<br/>AUTO · 30 min"]
    S05["S05 · Jenkins<br/>Tests unitaires<br/>AUTO · 1 h"]
    S06["S06 · Jenkins<br/>Publie sur Artifactory<br/>AUTO · 30 min"]
    S01 --> S02 --> S03 --> S04 --> S05 --> S06
  end
  subgraph INT["2 · Tests en environnement d’intégration"]
    direction LR
    S07["S07 · Développeur<br/>Prévient l'Integration Team<br/>MANUEL · 15 min"]
    S08["S08 · Integration Team<br/>Déploie en intégration<br/>MANUEL · 1 h"]
    S09["S09 · Integration Team<br/>Tests d'intégration<br/>MANUEL · 2 h"]
    KO["Si KO : retour<br/>au développeur (S02)"]
    S07 --> S08 --> S09 -. KO .-> KO
  end
  subgraph PROD["3 · Passage en production"]
    direction LR
    S10["S10 · Integration Team<br/>Prévient la Production Team<br/>MANUEL · 15 min"]
    W1[/"ATTENTE<br/>Validations manuelles<br/>+3 h (jusqu'à +6 h)"/]
    W2[/"ATTENTE<br/>5 approbations<br/>+24 h (parfois > 48 h)"/]
    S11["S11 · Production Team<br/>Déploie en production<br/>MANUEL · 1 h"]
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
Phase 1, développement et intégration continue : le Product Owner crée un
ticket Jira (S01), le développeur code dans GitLab (S02), puis prépare la
release à la main (S03, 1 h) ; Jenkins construit le code (S04, 30 min),
lance les tests unitaires (S05, 1 h) et publie l'artefact sur Artifactory
(S06, 30 min). Phase 2, tests en environnement d'intégration : le
développeur prévient l'Integration Team (S07, 15 min), qui déploie
l'application (S08, 1 h) puis la teste (S09, 2 h) ; en cas d'échec, le
travail retourne au développeur (S02). Phase 3, passage en production :
l'Integration Team prévient la Production Team (S10, 15 min) ; la demande
attend des validations manuelles (3 h en moyenne) et l'accord de cinq
personnes (24 h en moyenne) ; la Production Team déploie enfin en
production (S11, 1 h). Seules les étapes S04 à S06 sont automatisées.

**Indicateurs de la chaîne.**

| Indicateur | Valeur | Calcul et source |
|---|---|---|
| Étapes manuelles | 8 sur 11 (73 %) | Schéma organisationnel ; cohérent avec les 70 % de tâches de déploiement non automatisées du rapport annuel |
| Temps de traitement (*process time*), de S03 à S11 | 7 h 30, dont 5 h 30 manuelles et 2 h automatiques | Somme des durées du schéma organisationnel ; cohérent avec les 8 h de déploiement du rapport annuel |
| Attentes documentées | 27 h en moyenne ; 54 h ou plus au pire | Rapport annuel : validations manuelles (3 h, jusqu'à 6 h) et approbations (24 h, parfois plus de 48 h) |
| Délai estimé (*lead time*), de S03 à la production | Environ 34 h 30 en moyenne ; 61 h 30 ou plus au pire | Temps de traitement + attentes |
| Efficacité du flux (*flow efficiency*) | Environ 22 % en moyenne ; 12 % au pire | Temps de traitement ÷ délai × 100 |

**Hypothèses et limites.**

- Les deux attentes sont placées juste avant S11 : le rapport annuel situe
  les validations « avant le déploiement en production », et les
  approbations portent sur les « demandes de déploiement ».
- Ces attentes s'ajoutent aux durées des étapes, que le schéma
  organisationnel donne sans les inclure.
- Les durées sont des moyennes, et les autres attentes entre étapes ne sont
  pas chiffrées : le délai réel est donc au moins égal à l'estimation. Le
  guide DORA indique qu'une faible précision des données suffit en général
  pour une première cartographie.
- Le délai des changements (*change lead time*) de DORA va « du commit dans
  le gestionnaire de versions au déploiement en production »
  ([métriques DORA](https://dora.dev/guides/dora-metrics/)). Il n'est pas
  mesuré chez GlossaPro, et l'estimation ci-dessus n'en couvre qu'une
  partie : l'attente entre le commit (S02) et la préparation de la release
  (S03) n'est pas documentée.
- La cartographie a été établie à partir des documents, sans atelier avec
  les équipes. DORA recommande de la construire avec une équipe
  transverse : elle sera à confirmer en atelier au lancement de la
  transformation.

**Chaîne de réparation après incident.** Le guide DORA conseille de
cartographier aussi la chaîne de réparation (*recovery value stream*) :
le chemin suivi entre la détection d'un incident et le retour à un service
normal. Elle se rattache aux indicateurs de stabilité de DORA, dont le
taux d'échec des changements et le temps de rétablissement après un
déploiement raté. Les documents ne la décrivent pas étape par étape, mais
le rapport annuel donne les données suivantes.

| Phase | Donnée disponible (rapport annuel) |
|---|---|
| Détection | Environ 1 h : une attaque par déni de service (DDoS) et la panne d'un serveur n'ont été détectées qu'après une heure ; aucun tableau de bord centralisé |
| Interruption de service | 1 h (attaque), 90 min (panne d'un serveur), 2 h (panne de GlossaLearn, environ 15 % des utilisateurs actifs touchés, avec perte de données) |
| Résolution | 4 h en moyenne, pour un objectif de 1 h ; durée allongée de 30 % par les conflits entre GitLab, Jenkins et Artifactory |
| Restauration des données | 4 h après un incident matériel, avec 3 % des transactions des dernières 24 h perdues |
| Défauts après mise en production | 10 bugs critiques après le dernier déploiement, corrigés en urgence |
| Chemin d'un correctif urgent | Non documenté |

Deux remarques :

- Le temps moyen de résolution (4 h) porte sur tous les incidents, y
  compris ceux qui ne demandent aucune modification du code (attaque,
  panne matérielle). DORA mesure plus précisément le temps de
  rétablissement après un déploiement raté, que GlossaPro ne distingue pas.
- Le chemin d'un correctif urgent pose problème dans les deux cas
  possibles : s'il passe par les validations et les cinq approbations, il
  attend environ 27 h ; s'il les contourne, il échappe aux contrôles de la
  chaîne. Ce point est à clarifier avec le responsable infrastructure.

**Points de friction.** Ceux de la chaîne de livraison sont classés selon
les catégories du guide DORA : attentes, passages de relais entre équipes,
goulots d'étranglement, auxquels s'ajoutent les tâches manuelles
répétitives et les reprises (travail à refaire). Ceux de la chaîne de
réparation portent sur la détection, le rétablissement et la traçabilité.

| N° | Point de friction | Catégorie | Preuve |
|---|---|---|---|
| F1 | Préparation manuelle de la release (guide d'installation, tags, changelog) | Tâche manuelle répétitive | S03, 1 h à chaque release |
| F2 | Relais entre équipes par notification manuelle | Passage de relais | S07 et S10 ; erreurs de communication : 4 h de retard au dernier déploiement majeur (rapport annuel) |
| F3 | Déploiements manuels en intégration et en production | Tâche manuelle répétitive | S08 et S11, 1 h chacun |
| F4 | Tests d'intégration manuels, en fin de chaîne | Goulot et reprise | S09, 2 h ; retour à S02 en cas d'échec ; l'Integration Team (2 personnes) porte 3 h 15 des 7 h 30 de traitement (43 %) |
| F5 | Validations manuelles et approbation par cinq personnes | Attente | Environ 27 h en moyenne (rapport annuel) |
| F6 | Synchronisation instable entre GitLab et Jenkins | Reprise | 15 % des builds en erreur au dernier déploiement (rapport annuel) |
| F7 | Détection tardive des incidents | Détection | Attaque et panne d'un serveur détectées après une heure ; aucun tableau de bord centralisé (rapport annuel) |
| F8 | Rétablissement lent | Rétablissement | 4 h en moyenne pour un objectif de 1 h ; données restaurées en 4 h avec 3 % de transactions perdues (rapport annuel) |
| F9 | Chemin des correctifs urgents non défini | Traçabilité et attente | Non documenté : environ 27 h d'attente par la chaîne normale, aucun contrôle en dehors |
| F10 | Défauts découverts en production | Reprise | 10 bugs critiques après le dernier déploiement ; 40 % des tests automatisés pour un objectif de 80 % (rapport annuel) |

**À retenir.** Le délai de livraison vient surtout des attentes et des
relais entre équipes, pas du travail lui-même : environ 78 % du délai
estimé est de l'attente. Seule la partie confiée à Jenkins (S04 à S06) est
automatisée, et l'Integration Team, avec deux personnes, concentre près de
la moitié du temps de traitement. Côté stabilité, un incident est détecté
au bout d'une heure environ et résolu en 4 h en moyenne, quatre fois
l'objectif, et le chemin d'un correctif urgent n'est pas défini.

## 3. Analyse des besoins et des problématiques

<!-- Consigne du modèle : besoins fonctionnels et techniques priorisés ;
problématiques de productivité et de performance ; contraintes
transverses : accessibilité numérique (RGAA), inclusion des personnes en
situation de handicap (PSH), impact écologique ; indicateurs pertinents
pour évaluer la performance des processus actuels. La page Livrables
demande aussi des recommandations pour l'inclusion des PSH. -->

## 4. Analyse des solutions technologiques

<!-- Consigne du modèle : pour chaque comparaison : solutions étudiées et
critères de comparaison ; forces et limites de chaque option ; solution
retenue et justification au regard des contraintes du projet. -->

## 5. Conclusion

<!-- Consigne du modèle : synthétiser les principaux constats ; mettre en
évidence les priorités d'action ; introduire les orientations développées
dans le document technique et la proposition de processus DevOps. À
rédiger en dernier. -->

## Annexes

<!-- Consigne du modèle : documents complémentaires (modèles, diagrammes de
processus, études de cas). -->
