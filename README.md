
# Kraken

Tous vos jobs, une seule plateforme.

Projet M2 Data Engineering — EFREI 2026-2027.

Kraken automatise la détection, les tests, la
conteneurisation et le déploiement des jobs data
Python, dbt et Notebook dans Apache Airflow.

## Fonctionnalités

- Détection automatique du type de job.
- Six Dockerfiles : standalone et base.
- Workflow CI/CD réutilisable.
- Validation des manifestes avec JSON Schema.
- Contrôles de qualité bloquants.
- Publication des images sur GHCR.
- Génération automatique des DAGs.
- Déploiement GitOps avec git-sync.
- Rollback via git revert.
- Tests automatisés de la plateforme.

## Documentation

- [Stratégie CI/CD](docs/strategy.md)
- [Architecture](docs/architecture.md)
- [Runbook](docs/runbook.md)
- [Preuves d'exécution](docs/evidence.md)

## Démarrage rapide

```bash
cd airflow

export DOCKER_GID=$(stat -c '%g' /var/run/docker.sock)

docker compose -p kraken-final up -d --build
```

Airflow : http://localhost:8080

## Organisation

- [Kraken-Groupe-9](https://github.com/Kraken-Groupe-9)
- [Deployments](https://github.com/Kraken-Groupe-9/deployments)
- [Images GHCR](https://github.com/orgs/Kraken-Groupe-9/packages)
