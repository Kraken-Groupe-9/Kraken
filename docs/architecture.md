
# Architecture de Kraken

## 1. Vue d'ensemble

Organisation GitHub : Kraken-Groupe-9.

```mermaid
flowchart TD
    DEV[Développeur] --> JOB[Dépôt de job]
    JOB --> CALLER[Caller CI]
    CALLER --> CI[Workflow réutilisable Kraken]
    CI --> DETECT[Détection et validation]
    DETECT --> TEST[Lint et tests]
    TEST --> BUILD[Build Docker]
    TEST --> REPORTS[Artefacts CI]
    BUILD -->|Push sur main| GHCR[GitHub Container Registry]
    GHCR --> DEPLOY[Génération du DAG]
    DEPLOY -->|SSH deploy key| GIT[Deployments]
    GIT --> SYNC[git-sync]
    SYNC --> AIRFLOW[Airflow]
    AIRFLOW --> OP[DockerOperator]
    GHCR --> OP
    OP --> RUN[Exécution du conteneur]
```

## 2. Organisation des dépôts

| Dépôt | Responsabilité |
|---|---|
| kraken | Plateforme CI/CD, images, scripts et Airflow |
| deployments | DAGs générés automatiquement |
| kraken-sample-python | Job Python valide |
| kraken-sample-dbt | Job dbt valide |
| kraken-sample-notebook | Job Notebook valide |
| kraken-sample-python-broken-test | Test volontairement incorrect |
| kraken-sample-python-broken-manifest | Manifeste invalide |
| kraken-sample-two-types | Détection ambiguë |

## 3. Structure de Kraken

```text
kraken/
├── .github/workflows/
│   ├── kraken.yml
│   ├── images.yml
│   └── platform-tests.yml
├── images/
│   ├── python/
│   │   ├── Dockerfile.base
│   │   └── Dockerfile.standalone
│   ├── dbt/
│   │   ├── Dockerfile.base
│   │   └── Dockerfile.standalone
│   └── notebook/
│       ├── Dockerfile.base
│       └── Dockerfile.standalone
├── scripts/
│   ├── detect.py
│   ├── validate_manifest.py
│   └── render_dag.py
├── schema/
│   └── kraken.schema.json
├── airflow/
│   ├── Dockerfile
│   └── docker-compose.yml
├── tests/
├── docs/
└── requirements.txt
```

## 4. Détection des jobs

| Type | Marqueurs | Commande d'exécution |
|---|---|---|
| Python | requirements.txt et app/main.py | python -m app.main |
| dbt | dbt_project.yml | dbt build |
| Notebook | main.ipynb | papermill |

Exactement un type doit être détecté.

Une absence de type ou plusieurs types provoquent
un échec explicite du pipeline.

## 5. Pipeline réutilisable

### Detect

- Récupération du dépôt de job et de Kraken.
- Détection du type de job.
- Validation du manifeste avec JSON Schema et croniter.

### Lint-test

Installation des dépendances du job et des outils
de contrôle adaptés à son type.

| Type | Lint | Tests | Artefact |
|---|---|---|---|
| Python | Ruff | pytest | JUnit XML |
| dbt | SQLFluff | dbt build | Fichiers JSON de target/ |
| Notebook | nbQA + Ruff | Papermill | Notebook exécuté |

### Build-push

Le Dockerfile du job est utilisé s'il existe.
Sinon, Kraken sélectionne le Dockerfile.standalone
correspondant au type détecté.

La publication GHCR est réservée aux pushes sur main.

Format des images :

ghcr.io/kraken-groupe-9/<depot-job>:<sha>

Les labels OCI revision et source assurent la
traçabilité du commit et du dépôt.

### Deploy

Ce job s'exécute uniquement après un build réussi
et lors d'un push sur main.

Si kraken.yml est présent, render_dag.py génère un
DAG contenant un DockerOperator et une référence
à l'image identifiée par son SHA.

La CI commit et pousse le DAG dans deployments
avec une deploy key SSH.

En cas de concurrence, le pipeline tente un rebase
et renouvelle le push.

## 6. Déclencheurs

| Événement | Detect | Lint/tests | Build | Push GHCR | Deploy |
|---|---|---|---|---|---|
| Push feature | Oui | Oui | Oui | Non | Non |
| Pull request | Oui | Oui | Oui | Non | Non |
| Push main | Oui | Oui | Oui | Oui | Si manifeste |

Une étape en échec bloque les étapes dépendantes.

Le dépôt Kraken possède également deux workflows :

- images.yml : construction des images de base sur PR,
  push main et déclenchement manuel ; publication sur main.
- platform-tests.yml : lint et tests des scripts Kraken
  sur push et pull request.

## 7. Manifeste

Le manifeste kraken.yml appartient au dépôt de job.

```yaml
schedule: "0 6 * * *"
retries: 2
retry_delay_minutes: 5
timeout_minutes: 30
env:
  MODE: "production"
```

| Paramètre | Type | Défaut | Rôle |
|---|---|---|---|
| schedule | Cron valide | Obligatoire | Planification |
| retries | Entier >= 0 | 0 | Nombre de nouvelles tentatives |
| retry_delay_minutes | Entier > 0 | 5 | Délai entre tentatives |
| timeout_minutes | Entier > 0 | 60 | Durée maximale d'une tentative |
| env | Map string vers string | {} | Variables non secrètes |

Sans manifeste, le job peut être testé et publié,
mais aucun nouveau DAG n'est généré.

Les secrets ne doivent jamais être stockés dans
le manifeste. Ils doivent être gérés via les
mécanismes sécurisés d'Airflow.

## 8. Déploiement GitOps

Le dépôt deployments contient uniquement les DAGs
générés et les éventuels fichiers de structure.

git-sync surveille sa branche main toutes les
30 secondes et synchronise les fichiers dans un
volume partagé avec Airflow.

Airflow charge les DAGs depuis /git/current/dags.

DockerOperator utilise le socket Docker de l'hôte
pour lancer les conteneurs des jobs.

La CI ne se connecte jamais directement à Airflow.

## 9. Sécurité

- Dépôts et images GHCR publics.
- Exécution des jobs avec un utilisateur non-root.
- Permissions GitHub Actions limitées aux besoins.
- Clé privée de déploiement stockée comme secret.
- Branches main protégées.
- Bypass réservé aux deploy keys dans deployments.

L'accès au socket Docker est privilégié et doit
être réservé à une infrastructure de confiance.

## 10. Limites

Le projet utilise un environnement Airflow local
adapté à la démonstration.

Les fichiers produits par les jobs ne sont pas
persistés hors des conteneurs par défaut.

Le tag SHA assure la traçabilité, mais ne constitue
pas une garantie cryptographique d'immuabilité
équivalente à un digest d'image.
