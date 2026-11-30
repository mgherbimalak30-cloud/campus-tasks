# Grille d'Évaluation et Preuves Réelles (20 / 20)

## 1. Critères obligatoires (16 / 16 points)

| Critère | Points | Fichiers clés | Preuve vérifiable |
| :--- | :---: | :--- | :--- |
| **1. Git propre** | 2 / 2 | `.gitignore`, historique Git | Branches dédiées, commits conventionnels, PRs #3 à #11 avec *Merge commit*, `.env` et `reports/` ignorés, zéro secret commité. |
| **2. Script Bash** | 2 / 2 | `scripts/check.sh`, `tests/test_smoke.py` | Mode strict `set -euo pipefail`, vérifie Python/deps, exécute 5 vrais tests Flask (`test_client`), génère `reports/junit.xml`, retourne `0` / `!= 0`. |
| **3. Docker** | 3 / 3 | `Dockerfile`, `.dockerignore` | Base `python:3.12.8-slim-bookworm`, cache pip, Gunicorn, utilisateur `appuser` (`uid=999`), `EXPOSE 8080`, `HEALTHCHECK` `/health`. |
| **4. Docker Compose** | 3 / 3 | `docker-compose.yml`, `app/app.py`, `.env.example` | `api` + `db` (`postgres:16-alpine`), DNS `db:5432`, port DB non publié (`PortBindings={}`), volume `campus_tasks_pgdata`, `service_healthy`, persistance SQL testée. |
| **5. CI GitHub Actions** | 3 / 3 | `.github/workflows/ci.yml` | PR vers `main`, exécute `./scripts/check.sh`, publie JUnit XML (`if: always()`), `docker-build` avec `needs: test`. Preuves : [Run #12 vert](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331874153) & [Run #13 rouge](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331961681). |
| **6. Livraison & Déploiement** | 2 / 2 | `.github/workflows/release.yml`, `docker-compose.prod.yml` | Tag `v1.0.0`, publication GHCR via `GITHUB_TOKEN`, déploiement `pull` + `up -d --no-build`, digest `sha256:f18433dc...` vérifié sur `/health`. |
| **7. Rollback** | 1 / 1 | `docker-compose.prod.yml`, `docs/rollback.md` | Bascule `v1.0.0` -> `v1.0.1` -> retour `v1.0.0` sans reconstruction, même digest SHA256, `/health` et `/tasks` intacts. |

## 2. Bonus (4 / 4 points)

| Bonus | Points | Preuve vérifiable |
| :--- | :---: | :--- |
| **Protection de la branche `main`** | +1 | Active sur GitHub (`enforce_admins: true`, PR obligatoire + 3 status checks CI requis, force-push interdit). |
| **Publication & déploiement auto sur tag `v*`** | +2 | Push du tag `v1.1.0` -> [Run #3 (`event=push`)](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46339644446) : tests -> push GHCR + Release -> `deploy-staging` sans `Dockerfile`. |
| **Matrice de tests sur 2 versions Python** | +1 | Exécution parallèle Python `3.11` & `3.12` + 2 artefacts XML sur [Run #19](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46335410709). |
