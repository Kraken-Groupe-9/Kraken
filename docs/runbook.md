
# Runbook — Kraken

## 1. Prérequis

- Git
- Docker et Docker Compose
- Un accès à l'organisation Kraken-Groupe-9
- Python 3 pour les tests locaux de la plateforme

## 2. Démarrer Airflow

```bash
git clone https://github.com/Kraken-Groupe-9/kraken.git
cd kraken/airflow

export DOCKER_GID=$(stat -c '%g' /var/run/docker.sock)

docker compose -p kraken-final up -d --build
```

Interface Airflow : http://localhost:8080

Vérifier les services :

```bash
docker compose -p kraken-final ps
docker compose -p kraken-final logs git-sync
```

Vérifier les DAGs synchronisés :

```bash
docker compose -p kraken-final exec airflow \
  ls -la /git/current/dags
```

## 3. Ajouter un nouveau job

Créer un dépôt public dans l'organisation.

Respecter les marqueurs d'un seul type :

- Python : requirements.txt et app/main.py.
- dbt : dbt_project.yml et profiles.yml.
- Notebook : main.ipynb.

Ajouter les dépendances nécessaires et les tests.

Créer le manifeste kraken.yml à la racine :

```yaml
schedule: "0 6 * * *"
retries: 2
retry_delay_minutes: 5
timeout_minutes: 30
```

Créer .github/workflows/ci.yml :

```yaml
name: kraken

on:
  push:
  pull_request:

permissions:
  contents: read
  packages: write

jobs:
  kraken:
    uses: Kraken-Groupe-9/kraken/.github/workflows/kraken.yml@main
    secrets:
      KRAKEN_DEPLOY_KEY: ${{ secrets.KRAKEN_DEPLOY_KEY }}
```

Autoriser le dépôt à utiliser le secret
d'organisation KRAKEN_DEPLOY_KEY.

Si aucun Dockerfile n'est fourni, Kraken utilise
automatiquement son Dockerfile standalone.

Pour utiliser une image de base, ajouter par exemple :

```dockerfile
FROM ghcr.io/kraken-groupe-9/kraken-python
```

Adapter le nom de l'image au type de job.

## 4. Déployer une version

Créer une branche :

```bash
git switch main
git pull origin main
git switch -c feature/update-job
```

Modifier le code, puis :

```bash
git add .
git commit -m "feat: update job"
git push -u origin feature/update-job
```

Ouvrir une pull request et attendre les checks verts.

Après validation et merge :

1. La CI construit et publie l'image sur GHCR.
2. Le DAG est généré dans deployments.
3. git-sync récupère le DAG.
4. Airflow planifie les prochaines exécutions.

Lors de la première publication d'un package GHCR,
rendre celui-ci public dans Package settings.

Cette configuration initiale n'est pas nécessaire
pour les versions suivantes.

## 5. Vérifier un déploiement

Récupérer le SHA du job :

```bash
git switch main
git pull origin main
git rev-parse HEAD
```

Dans deployments :

```bash
git pull origin main
ls dags/
cat dags/kraken-sample-python.py
```

Vérifier que le SHA de l'image correspond au
commit du dépôt de job.

Dans Airflow :

1. Vérifier que le DAG est présent et actif.
2. Déclencher manuellement une exécution de contrôle.
3. Vérifier que run_job passe en success.
4. Consulter les logs.

Les exécutions suivantes sont planifiées selon
le cron du manifeste.

## 6. Rollback

Identifier le commit à annuler :

```bash
git switch main
git pull origin main
git log --oneline -10
```

Créer une branche de rollback :

```bash
git switch -c fix/rollback
git revert --no-edit SHA_DU_COMMIT
git push -u origin fix/rollback
```

Ouvrir une PR et merger après validation.

Le revert produit un nouveau commit et déclenche
automatiquement la publication d'une nouvelle image
et la génération du DAG correspondant.

Le code métier revient à son état précédent,
mais le SHA de déploiement est nouveau.

Ne jamais modifier manuellement le DAG dans
deployments pour effectuer un rollback.

## 7. Dépannage

| Problème | Vérification |
|---|---|
| Aucun type détecté | Vérifier les fichiers marqueurs |
| Plusieurs types détectés | Supprimer les marqueurs non pertinents |
| Manifeste invalide | Vérifier le cron et les types des paramètres |
| Lint-test rouge | Consulter les logs et artefacts CI |
| Image inaccessible | Vérifier le tag SHA et la visibilité GHCR |
| Échec du push deployments | Vérifier le secret SSH et le bypass |
| DAG absent | Vérifier deployments et les logs git-sync |
| Permission Docker refusée | Vérifier DOCKER_GID et le socket Docker |
| Échec Airflow | Consulter les logs de run_job |

## 8. Tests de la plateforme

Depuis la racine de Kraken :

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
pip install pytest ruff

ruff check scripts tests
python -m pytest -v
```

## 9. Arrêter Airflow

```bash
cd airflow
docker compose -p kraken-final down
```

Ne pas utiliser down -v sauf si la suppression
des volumes est intentionnelle.
