# Campus Tasks — Chaîne DevOps Complète (CI/CD, Docker, PostgreSQL 16 & GHCR)

![CI Status](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/workflows/ci.yml/badge.svg)
![Release GHCR](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/workflows/release.yml/badge.svg)

Projet individuel de fin de module **DevOps** — **3e année DSI, ISET Nabeul**.

---

## 1. Présentation de Campus Tasks

**Campus Tasks** est une API REST Python/Flask de gestion de tâches étudiantes persistées dans **PostgreSQL 16**. L'application expose des points de terminaison métier (`GET /tasks`, `POST /tasks`) ainsi que deux routes d'observabilité (`GET /health` et `GET /info`) utilisées par les sondes Docker (`HEALTHCHECK`), l'orchestration Docker Compose et les pipelines de déploiement/rollback.

## 2. Objectifs pédagogiques DevOps

L'objectif principal est d'industrialiser le cycle de vie complet de l'application :
- Gestion de code source rigoureuse par branches thématiques, Pull Requests et protection de la branche `main`.
- Automatisation locale reproductible via un script Bash en mode strict (`scripts/check.sh`).
- Conteneurisation sécurisée (image légère explicite, utilisateur non-root, WSGI Gunicorn, `HEALTHCHECK`).
- Orchestration multi-conteneurs isolée (`api` + `db` PostgreSQL non exposée sur l'hôte, volume persistant).
- Intégration Continue (matrice Python `3.11` & `3.12`, artefacts JUnit XML, build conditionné par `needs`).
- Livraison Continue d'images immuables sur **GitHub Container Registry (GHCR)**, déploiement **sans reconstruction (`--no-build`)** et procédure de **rollback** instantanée vérifiée par digest SHA256.

## 3. Technologies utilisées

| Domaine | Technologie / Version exacte dans le dépôt |
| :--- | :--- |
| Langage & API | Python `3.12` (matrice CI `3.11` & `3.12`), `Flask==3.1.0` |
| Serveur WSGI | `gunicorn==23.0.0` (2 workers, 2 threads) |
| Base de données & Driver | `postgres:16-alpine`, `psycopg[binary]==3.2.13` |
| Tests & Rapports | `pytest==8.3.5`, rapport JUnit XML (`reports/junit.xml`) |
| Conteneurisation | `Dockerfile` (`python:3.12.8-slim-bookworm`), Docker Compose v2 |
| CI/CD & Registre | GitHub Actions (`ci.yml`, `release.yml`), GitHub Container Registry (`ghcr.io`) |

## 4. Architecture de l'application

```mermaid
flowchart LR
    Client["Client HTTP / Jury<br/>127.0.0.1:8081"] -->|"8081:8080"| API["Service: api<br/>Flask + Gunicorn<br/>USER appuser (uid 999)<br/>HEALTHCHECK /health"]
    subgraph DockerNet["Réseau interne Docker (campus-tasks_default)"]
        API -->|"TCP db:5432<br/>(non publié sur l'hôte)"| DB["Service: db<br/>postgres:16-alpine<br/>HEALTHCHECK pg_isready"]
    end
    DB --- Vol[("Volume persistant<br/>campus_tasks_pgdata")]
```

- **Isolation réseau** : Seul le service `api` publie un port sur l'hôte (`8081->8080`). Le service `db` (`5432/tcp`) ne déclare aucune section `ports:` (`PortBindings={}`).
- **Démarrage ordonné** : `api` attend que PostgreSQL passe à l'état `healthy` grâce à `depends_on: db: condition: service_healthy`.

## 5. Structure du dépôt

```text
campus-tasks/
├── .github/workflows/
│   ├── ci.yml                  # CI sur PR et push main (Matrice Python 3.11/3.12 + Build Docker)
│   └── release.yml             # CD sur tag v* (Tests -> Push GHCR + Release -> Deploy sans rebuild)
├── app/
│   └── app.py                  # API Flask (/health, /info, /tasks) connectée à PostgreSQL
├── docs/
│   ├── api.md                  # Spécification des routes HTTP
│   ├── architecture.md         # Architecture détaillée des conteneurs et flux
│   ├── ci-cd.md                # Détail des pipelines GitHub Actions et preuves
│   ├── deployment.md           # Livraison GHCR et déploiement sans reconstruction
│   ├── fiche-soutenance.md     # Fiche synthétique d'une page (soutenance 10 min)
│   ├── grille-evaluation.md    # Correspondance complète avec le barème (20/20)
│   ├── installation.md         # Guide d'installation et configuration locale
│   └── rollback.md             # Procédure et preuves réelles du rollback v1.0.1 -> v1.0.0
├── scripts/
│   └── check.sh                # Script Bash strict : env Python, dépendances, Pytest, rapport XML
├── tests/
│   └── test_smoke.py           # 5 tests fonctionnels réels via Flask test_client()
├── .dockerignore               # Exclusions du contexte de build Docker
├── .env.example                # Modèle de variables d'environnement (sans secret)
├── .gitignore                  # Exclusions Git (.env, .venv, caches, reports/, *.db)
├── Dockerfile                  # Image Python 3.12.8-slim-bookworm non-root + HEALTHCHECK
├── docker-compose.yml          # Orchestration locale (avec build) + PostgreSQL 16
├── docker-compose.prod.yml     # Orchestration de déploiement GHCR (SANS directive build)
├── requirements.txt            # Dépendances de production figées
└── requirements-dev.txt        # Dépendances de test figées (pytest==8.3.5)
```

## 6. Installation et prérequis

- **Système** : Linux ou Windows avec **WSL2 (Ubuntu)**
- **Outils requis** : `git`, `python3` (`venv` + `pip`), **Docker Engine** et **Docker Compose v2**

```bash
git clone https://github.com/mgherbimalak30-cloud/campus-tasks.git
cd campus-tasks
```

## 7. Configuration des variables d'environnement

Aucun mot de passe n'est codé en dur dans le dépôt. Créez votre fichier `.env` local (ignoré par Git) à partir du modèle `.env.example` :

```bash
cp .env.example .env
```

Variables définies dans `.env.example` :
- `PORT=8080` (port interne du conteneur Gunicorn) et `API_HOST_PORT=8081` (port publié sur l'hôte)
- `APP_VERSION=1.0.1` / `IMAGE_TAG=v1.0.0` (version cible)
- `DB_HOST=db`, `DB_PORT=5432`, `DB_NAME=campustasks`, `DB_USER=campus_user`, `DB_PASSWORD=...`

## 8. Démarrage en une commande avec Docker Compose

```bash
cp -n .env.example .env && docker compose up -d --build
```

Vérifier l'état `healthy` des deux services :
```bash
docker compose ps
```

## 9. Vérification de `/health`, `/info` et de la persistance PostgreSQL

```bash
# Santé du service et de la connexion SQL (SELECT 1)
curl -i http://127.0.0.1:8081/health
# -> HTTP/1.1 200 OK | {"database":"connected","status":"ok","version":"..."}

# Métadonnées et version déployée
curl -s http://127.0.0.1:8081/info

# Création et lecture d'une tâche persistée dans PostgreSQL 16
curl -s -X POST http://127.0.0.1:8081/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Preparer soutenance DevOps ISET Nabeul","done":false}'
curl -s http://127.0.0.1:8081/tasks
```

## 10. Exécution des tests et du script `scripts/check.sh`

Le script Bash `scripts/check.sh` fonctionne en mode strict (`set -euo pipefail`) : il vérifie Python/venv, synchronise `requirements.txt` et `requirements-dev.txt`, lance les 5 tests fonctionnels Pytest et génère `reports/junit.xml`.

```bash
./scripts/check.sh
echo "Code retour : $?"
```
- Retourne **`0`** si les 5 tests passent et que `reports/junit.xml` est généré.
- Retourne un **code non nul** dès la moindre erreur d'environnement, de dépendance ou d'assertion.

## 11. Organisation Git, branches et Pull Requests

- Chaque évolution a été développée sur une branche dédiée (`integration/atelier-05`, `chore/git-gitignore`, `feat/check-script`, `feat/docker-setup`, `feat/ci-workflow`, `feat/release-ghcr`, `chore/release-1.0.1`, `feat/bonus-ci-cd-matrix`, `docs/final-soutenance`).
- Commits conventionnels explicites (`feat:`, `ci:`, `chore:`, `docs:`, `test:`).
- Fusions sur `main` exclusivement par Pull Requests avec *Merge commit* (`--no-ff`) après passage au vert des vérifications GitHub Actions.
- Vérification d'absence de fichiers sensibles : `git check-ignore -v .env reports/junit.xml .pytest_cache`.

## 12. Fonctionnement de l'Intégration Continue (GitHub Actions)

Le fichier `.github/workflows/ci.yml` se déclenche sur chaque `pull_request` ciblant `main` (et sur `push` vers `main`) :
1. **Job `test`** : installe les dépendances, exécute `./scripts/check.sh` et publie systématiquement (`if: always()`) le rapport `reports/junit.xml` en artefact.
2. **Job `docker-build`** (`needs: test`) : construit l'image Docker (`push: false`) **uniquement** si toute la matrice de tests a réussi.
   - **Preuve PR verte (#7)** : [PR #7](https://github.com/mgherbimalak30-cloud/campus-tasks/pull/7) — [Run #12](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331874153) (`test` ✅ → `docker-build` ✅ + artefact publié).
   - **Preuve PR rouge (#8, fermée sans fusion)** : [PR #8](https://github.com/mgherbimalak30-cloud/campus-tasks/pull/8) — [Run #13](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331961681) (`test` ❌ → artefact XML publié quand même → `docker-build` automatiquement **`skipped`**).

## 13. Bonus — Matrice de tests Python 3.11 et 3.12 (+1 point)

Le job `test` s'exécute en parallèle (`fail-fast: false`) sur **Python `3.11`** et **Python `3.12`** et publie deux artefacts distincts : `junit-test-report-py3.11` et `junit-test-report-py3.12` ([Run #19](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46335410709)).

## 14. Bonus — Protection de la branche `main` (+1 point)

La protection GitHub est activée sur `main` (`enforce_admins: true`, `allow_force_pushes: false`, `allow_deletions: false`) :
- Tout push direct est bloqué ; passage obligatoire par Pull Request.
- Fusion bloquée tant que les **3 checks requis** (`Tests Python 3.11`, `Tests Python 3.12`, `Construction de l'image Docker`) ne sont pas au statut `success`.

## 15. Publication automatique sur GHCR (+2 points Bonus inclus)

Le workflow `.github/workflows/release.yml` se déclenche automatiquement sur tout push d'un tag versionné `v*` (`git tag -a vX.Y.Z && git push origin vX.Y.Z`) :
1. Exécute la matrice de validation Python `3.11` & `3.12` via `./scripts/check.sh`.
2. S'authentifie sur `ghcr.io` avec `${{ secrets.GITHUB_TOKEN }}` (`permissions: packages: write, contents: write`, zéro secret personnel stocké).
3. Construit et publie l'image immuable `ghcr.io/mgherbimalak30-cloud/campus-tasks:<tag>` et crée la GitHub Release contenant son digest SHA256.
4. Exécute le job `deploy-staging` qui vérifie le déploiement réel sans `Dockerfile` (`sparse-checkout` de `docker-compose.prod.yml` seul).

## 16. Déploiement sans reconstruction

Le fichier `docker-compose.prod.yml` ne contient **aucune directive `build:`**. Le déploiement télécharge et exécute exactement le binaire d'image publié sur GHCR :

```bash
export IMAGE_TAG=v1.1.0
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d --no-build
curl -fsS http://127.0.0.1:8081/health
```

## 17. Procédure de Rollback (sans reconstruction)

En cas d'anomalie sur une nouvelle version (ex. `v1.0.1` ou `v1.1.0`), le retour arrière vers `v1.0.0` s'effectue en pointant `IMAGE_TAG` vers l'image précédente déjà publiée sur GHCR, sans aucun `docker build` et sans perte des données PostgreSQL :

```bash
sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=v1.0.0/' .env
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d --no-build
curl -fsS http://127.0.0.1:8081/health
curl -fsS http://127.0.0.1:8081/info
```

## 18. Liens officiels (GitHub Actions, Releases & Images GHCR)

- **Package GHCR** : https://github.com/users/mgherbimalak30-cloud/packages/container/package/campus-tasks
- **Release `v1.0.0`** (`sha256:f18433dc10bc8465daf5c44eb478ddff5b91a2af69a72ced3732ec45a6173381`) : https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.0.0
- **Release `v1.0.1`** (`sha256:a5cea8e379fc0802f2f823acc753638fca2c9c2eee823a601f427b86b3125d0b`) : https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.0.1
- **Release auto `v1.1.0`** (`sha256:576383f4f7e082080dc7ba2206b64d121aa14cb25a550c8c8dcaceddef3a5805`) : https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.1.0 — [Run auto sur tag #3](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46339644446)
- **CI Matrice Python 3.11 & 3.12** : [PR #11](https://github.com/mgherbimalak30-cloud/campus-tasks/pull/11) — [Run #19](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46335410709)
- **CI Démonstration PR verte vs PR rouge** : [Run #12 (Vert)](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331874153) | [Run #13 (Rouge, `docker-build` skipped)](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331961681)

## 19. Bilan des 16 points obligatoires et des 4 points bonus (20 / 20)

| Critère | Barème | Statut | Référence dans le dépôt |
| :--- | :---: | :---: | :--- |
| 1. Git propre (branches, PRs, `.gitignore`, zéro secret) | 2 pts | Validé | PRs #3 à #11, `.gitignore` |
| 2. Script Bash `scripts/check.sh` (strict, deps, tests, XML) | 2 pts | Validé | `scripts/check.sh`, `tests/test_smoke.py` |
| 3. Docker (`python:3.12.8-slim-bookworm`, non-root, `HEALTHCHECK`) | 3 pts | Validé | `Dockerfile`, `.dockerignore` |
| 4. Docker Compose (`api` + `db` PostgreSQL 16 isolée, volume, healthcheck) | 3 pts | Validé | `docker-compose.yml`, `app/app.py` |
| 5. CI GitHub Actions (PR vers `main`, `check.sh`, artefact XML, `needs`) | 3 pts | Validé | `.github/workflows/ci.yml` |
| 6. Livraison GHCR & déploiement sans reconstruction | 2 pts | Validé | `.github/workflows/release.yml`, `docker-compose.prod.yml` |
| 7. Rollback démontré (`v1.0.1` -> `v1.0.0` sans rebuild) | 1 pt | Validé | `docs/rollback.md` |
| **Bonus 1** — Protection de la branche `main` | +1 pt | Validé | Paramètres GitHub `branches/main/protection` |
| **Bonus 2** — Publication & déploiement auto sur tag `v*` | +2 pts | Validé | `.github/workflows/release.yml` (`v1.1.0`) |
| **Bonus 3** — Matrice de tests Python `3.11` & `3.12` | +1 pt | Validé | `.github/workflows/ci.yml` |
| **TOTAL** | **20 / 20** | **Complet** | Détails dans `docs/grille-evaluation.md` |
