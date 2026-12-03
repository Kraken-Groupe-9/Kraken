
# Stratégie CI/CD — Kraken

## 1. Objectif

Kraken est une plateforme d'intégration et de déploiement
continu destinée aux jobs data Python, dbt et Notebook.

L'objectif est d'automatiser la chaîne allant du commit
d'un développeur jusqu'à l'exécution planifiée dans Airflow,
tout en réduisant les erreurs humaines et en garantissant
la traçabilité des versions déployées.

## 2. Choix de l'outil CI/CD

### Comparaison : GitHub Actions et Jenkins

| Critère | GitHub Actions | Jenkins |
|---|---|---|
| Efficacité | Intégration native à GitHub, runners disponibles et cache | Performances dépendantes de l'infrastructure configurée |
| Maintenabilité | Workflows YAML versionnés, service hébergé | Serveur et plugins à administrer |
| Réutilisation | Workflows réutilisables avec workflow_call | Shared Libraries et pipelines |
| Sécurité | Secrets, permissions et protections GitHub intégrés | Gestion des credentials et permissions à configurer |
| Flexibilité | Runners hébergés ou auto-hébergés | Forte personnalisation de l'infrastructure |

### Justification

GitHub Actions a été retenu pour son intégration native
avec les dépôts GitHub, GHCR et les pull requests.

Le workflow réutilisable permet de centraliser les règles
de qualité et de déploiement dans Kraken. Chaque nouveau
job utilise uniquement un caller CI minimal.

Cette approche réduit la duplication du code et facilite
la maintenance de la plateforme.

Jenkins offre davantage de contrôle sur l'infrastructure,
mais introduit une charge d'administration supplémentaire
peu adaptée au périmètre du projet.

## 3. Choix de l'orchestrateur

### Comparaison : Apache Airflow et Prefect

| Critère | Apache Airflow | Prefect |
|---|---|---|
| Efficacité | Planification par DAG, retries et exécution Docker | Exécution flexible de workflows Python |
| Maintenabilité | DAGs versionnés et interface de supervision | Définition des workflows en Python et gestion des deployments |
| Observabilité | Historique des runs, tâches et logs | Suivi des flows, tâches et états |
| Intégration | DockerOperator et synchronisation Git | Workers et work pools |
| Complexité | Infrastructure plus lourde | Approche Python généralement plus directe |

### Justification

Airflow a été retenu pour ses fonctionnalités de
planification, de supervision et de gestion des retries.

DockerOperator permet d'exécuter chaque job dans un
conteneur indépendant, sans installer ses dépendances
dans Airflow.

La synchronisation des DAGs avec git-sync permet
d'appliquer une approche GitOps : Git constitue la
source de vérité des déploiements.

Prefect constitue une alternative pertinente, notamment
pour des workflows Python dynamiques. Airflow répond
cependant directement aux besoins de planification et
d'exécution conteneurisée du projet.

## 4. Stratégie de conteneurisation

Docker garantit un environnement d'exécution isolé
et reproductible.

Deux modes sont disponibles pour chaque type de job :

- Standalone : Kraken fournit le Dockerfile lorsque
  le dépôt de job n'en possède pas.
- Base : le développeur utilise une image de base
  Kraken contenant des instructions ONBUILD.

Les images utilisent une base Python officielle,
un utilisateur non-root et une installation pip
sans cache.

Les images des jobs sont publiées sur GHCR avec le
SHA du commit et des labels OCI de traçabilité.

## 5. Modèle de collaboration

### Rôles

- Développeur : écrit le code métier et les tests.
- Mainteneur Kraken : maintient les workflows,
  les images de base et les scripts de la plateforme.
- Reviewer : vérifie les modifications avant leur
  intégration dans main.
- CI : vérifie, construit, publie et déploie les jobs.

### Flux de travail

1. Création d'une branche de travail.
2. Modification du code et commit.
3. Push de la branche.
4. Ouverture d'une pull request.
5. Exécution des contrôles automatisés.
6. Review et merge après validation.
7. Publication et déploiement automatiques.

Les branches main sont protégées par des rulesets.

Le projet étant réalisé individuellement, aucune
approbation par un second membre n'est actuellement
exigée. Cette adaptation reste soumise à la validation
de l'enseignant. Les contrôles CI restent obligatoires.

## 6. Qualité et traçabilité

Les contrôles bloquants comprennent :

- La détection d'un type de job unique.
- La validation du manifeste.
- Le lint adapté au type de job.
- Les tests automatisés.
- La construction de l'image Docker.

La plateforme possède également ses propres tests
automatisés pour la détection, la validation des
manifestes et la génération des DAGs.

Les rapports de tests sont conservés en artefacts CI.

Les images sont identifiées par le SHA du commit,
ce qui permet de retrouver le code source correspondant
à chaque version déployée.

## 7. Stratégie de rollback

Le rollback est effectué avec git revert dans le
dépôt du job.

Le commit de revert passe par le même pipeline CI/CD
qu'une modification classique.

Aucune modification manuelle des DAGs générés
n'est nécessaire.
