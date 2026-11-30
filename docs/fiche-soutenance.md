# Fiche de Soutenance DevOps (1 Page) — Campus Tasks

**Étudiante** : Malak Mgherbi (3e année DSI — ISET Nabeul) | **Dépôt** : `github.com/mgherbimalak30-cloud/campus-tasks`

## 1. Présentation, Objectifs & Stack Technique
**Campus Tasks** est une API REST de gestion de tâches (`Flask==3.1.0`, `gunicorn==23.0.0`, `psycopg[binary]==3.2.13`) adossée à **PostgreSQL 16** (`postgres:16-alpine`). **Objectif** : industrialiser une chaîne DevOps complète, sécurisée et reproductible de bout en bout (Git, Bash, Docker, Compose, CI/CD GitHub Actions, registre GHCR, déploiement sans rebuild et rollback).

## 2. Architecture & Version Déployée
- **`api`** (`python:3.12.8-slim-bookworm`) : utilisateur non-root `appuser` (`uid=999`), port hôte `8081->8080`, `HEALTHCHECK` sur `GET /health` (vérifie `SELECT 1` en base), `depends_on: db: condition: service_healthy`.
- **`db`** (`postgres:16-alpine`) : accessible uniquement sur le réseau interne Docker via le nom DNS `db:5432` (**zéro port publié sur l'hôte**, `PortBindings={}`), volume persistant nommé `campus_tasks_pgdata`, `HEALTHCHECK` `pg_isready`.
- **Versions GHCR immuables disponibles** : `v1.0.0` (`sha256:f18433dc...`), `v1.0.1` (`sha256:a5cea8e3...`) et `v1.1.0` (`sha256:576383f4...`, active).

## 3. Validation des 7 Critères Obligatoires (16/16) & des 3 Bonus (+4/4 = 20/20)
1. **Git propre (2 pts)** : branches par fonctionnalité, commits conventionnels, PRs #3 à #11, `.gitignore` strict (zéro secret `.env`).
2. **Script Bash (2 pts)** : `scripts/check.sh` (`set -euo pipefail`), vérifie Python/deps, lance 5 vrais tests Flask, produit `reports/junit.xml`.
3. **Docker (3 pts)** : base explicite, cache des couches pip, `.dockerignore` complet, Gunicorn, `USER appuser`, `HEALTHCHECK`.
4. **Docker Compose (3 pts)** : `api` + `db` isolée, variables `.env`, volume persistant et `service_healthy` prouvés après redémarrage.
5. **CI GitHub Actions (3 pts)** : `ci.yml` sur PR vers `main`, `check.sh`, artefact XML (`if: always()`), `docker-build` avec `needs: test`.
6. **Livraison GHCR (2 pts)** : images versionnées via `GITHUB_TOKEN`, déployées via `docker-compose.prod.yml` sans directive `build:`.
7. **Rollback (1 pt)** : bascule instantanée `v1.0.1` -> `v1.0.0` par tag GHCR sans reconstruction, données PostgreSQL intactes.
- **Bonus (+4 pts)** : Protection de `main` (+1) | CD auto sur `push` tag `v*` avec job `deploy-staging` (+2) | Matrice Python `3.11` & `3.12` (+1).

## 4. Preuves GitHub Clés & Commandes Essentielles
- **CI Verte (#7)** : `.../actions/runs/46331874153` | **CI Rouge (#8, `docker-build` skipped)** : `.../actions/runs/46331961681`
- **Matrice 3.11/3.12 (#11)** : `.../actions/runs/46335410709` | **Release & Deploy auto `v1.1.0`** : `.../actions/runs/46339644446`

```bash
./scripts/check.sh                                                        # 1. Vérification locale + rapport XML
docker compose up -d --build && curl -s http://127.0.0.1:8081/health      # 2. Stack complète + santé DB
sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=v1.0.0/' .env && \
  docker compose -f docker-compose.prod.yml pull && \
  docker compose -f docker-compose.prod.yml up -d --no-build              # 3. Rollback sans reconstruction
```

## 5. Déroulement Chronologique de la Démonstration (10 minutes)
- **00:00 – 01:30 | Architecture & Git** : Présenter le schéma `api`/`db`, les PRs fusionnées, `.gitignore` et la protection active de `main`.
- **01:30 – 03:00 | Qualité locale** : Exécuter `./scripts/check.sh` (code `0`, 5 tests Flask) et ouvrir `reports/junit.xml`.
- **03:00 – 05:00 | Docker & Compose** : Montrer `Dockerfile` (`appuser`), `docker compose ps` (`healthy`), l'absence de port hôte sur `db` et la persistance d'une tâche dans PostgreSQL.
- **05:00 – 07:00 | CI/CD & Bonus** : Montrer sur GitHub le Run #19 (matrice 3.11/3.12), le Run #13 (PR rouge où `docker-build` est `skipped` mais l'artefact XML publié) et le Run #3 (publication + déploiement auto sur tag `v1.1.0`).
- **07:00 – 10:00 | Déploiement GHCR & Rollback en direct** : Vérifier `/info` (`1.1.0`), exécuter le rollback sans rebuild vers `v1.0.0`, vérifier `/health` (`1.0.0`), le digest SHA256 et la conservation des tâches PostgreSQL.
