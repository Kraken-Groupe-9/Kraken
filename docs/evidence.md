
# Preuves d'exécution

## 1. Jobs valides

Les trois types de jobs ont été intégrés à Kraken,
publiés sur GHCR, déployés automatiquement et
exécutés avec succès dans Airflow.

| Job | CI/CD | Airflow |
|---|---|---|
| Python | Succès | Succès |
| dbt | Succès | Succès |
| Notebook | Succès | Succès |

## 2. Rapports de tests

| Job | Artefact | Exécutions CI |
|---|---|---|https://github.com/Kraken-Groupe-9/kraken-sample-python/actions/runs/47085364207/artifacts/15707398938 |
| dbt | dbt-test-report | https://github.com/Kraken-Groupe-9/kraken-sample-dbt/actions/runs/47074813116/artifacts/15703940955|
| Notebook | notebook-test-report | https://github.com/Kraken-Groupe-9/kraken-sample-notebook/actions/runs/47075696889/artifacts/15702559144 |
| Kraken | platform-test-report | https://github.com/Kraken-Groupe-9/Kraken/actions/runs/47087084099/artifacts/15708368075 |

## 3. Tests négatifs

| Scénario | Étape bloquée | Résultat |
|---|---|---|
| Test Python incorrect | lint-test | Échec attendu |
| Manifeste invalide | detect | Échec attendu |
| Deux types détectés | detect | Échec attendu |

Pull requests de démonstration :

- [Broken test](https://github.com/Kraken-Groupe-9/kraken-sample-python-broken-test/pull/1)
- [Broken manifest](https://github.com/Kraken-Groupe-9/kraken-sample-python-broken-manifest/pull/1)
- [Two types](https://github.com/Kraken-Groupe-9/kraken-sample-two-types/pull/1)

Les étapes de construction, publication et
déploiement sont bloquées après ces échecs.

## 4. Rollback

Le rollback a été démontré sur kraken-sample-python.

1. Exécution de la version initiale.
2. Modification du message de sortie.
3. Merge et déploiement automatique de la version 2.
4. Vérification du nouveau message dans Airflow.
5. Revert du commit via une pull request.
6. Publication et déploiement automatiques.
7. Vérification du retour au message initial.

[Historique des commits du job Python](https://github.com/Kraken-Groupe-9/kraken-sample-python/commits/main/)

[Historique des déploiements](https://github.com/Kraken-Groupe-9/deployments/commits/main/)

## 5. Images Docker

[Packages GHCR de l'organisation](https://github.com/orgs/Kraken-Groupe-9/packages)

Images de base :

- kraken-python
- kraken-dbt
- kraken-notebook

Images des jobs :

- kraken-sample-python
- kraken-sample-dbt
- kraken-sample-notebook

## 6. DAGs générés

[Dépôt Deployments](https://github.com/Kraken-Groupe-9/deployments)
