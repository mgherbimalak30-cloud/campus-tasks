# Pipelines CI/CD GitHub Actions — Campus Tasks

## 1. Workflow d'Intégration Continue (`.github/workflows/ci.yml`)

- **Déclencheurs** : `pull_request` vers `main` et `push` sur `main`.
- **Permissions minimales** : `contents: read`.
- **Job 1 — `test` (Matrice Python `3.11` & `3.12`)** :
  - Configure Python avec cache `pip`, installe `requirements.txt` et `requirements-dev.txt`.
  - Exécute `./scripts/check.sh`.
  - Publie systématiquement (`if: always()`) les rapports JUnit XML `junit-test-report-py3.11` et `junit-test-report-py3.12`.
- **Job 2 — `docker-build` (`needs: test`)** :
  - Bloqué automatiquement si l'une des versions Python échoue.
  - Construit l'image Docker depuis `./Dockerfile` avec `push: false`.

### Preuves réelles enregistrées sur GitHub
- **PR Verte (#7)** : https://github.com/mgherbimalak30-cloud/campus-tasks/pull/7 — [Run #12](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331874153) (`test` ✅, `docker-build` ✅, artefact XML disponible).
- **PR Rouge de démonstration (#8, fermée sans fusion)** : https://github.com/mgherbimalak30-cloud/campus-tasks/pull/8 — [Run #13](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46331961681) (`test` ❌ sur `./scripts/check.sh`, artefact XML `767 B` publié malgré l'échec, `docker-build` **`skipped`**).
- **PR Matrice Python 3.11 & 3.12 (#11)** : https://github.com/mgherbimalak30-cloud/campus-tasks/pull/11 — [Run #19](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46335410709).

## 2. Protection de la branche `main`

La branche `main` est protégée sur GitHub (`branches/main/protection`) :
- `enforce_admins: true` (s'applique également au propriétaire du dépôt).
- Obligation de passer par une Pull Request et réussite obligatoire des 3 checks (`Tests Python 3.11`, `Tests Python 3.12`, `Construction de l'image Docker`) avec branche à jour (`strict: true`).
- Interdiction des force-pushes et de la suppression de branche.

## 3. Workflow de Livraison et Déploiement Automatiques (`.github/workflows/release.yml`)

- **Déclencheur automatique** : `push: tags: ["v*"]` (ainsi que `workflow_dispatch` de secours sur un tag existant). Aucun push ordinaire de branche ne publie d'image.
- **Authentification sans secret externe** : `${{ secrets.GITHUB_TOKEN }}` (`contents: write`, `packages: write`).
- **Enchaînement des 3 jobs** :
  1. `test` : matrice Python `3.11` & `3.12` sur la révision exacte du tag.
  2. `publish-ghcr` (`needs: test`) : construit et pousse `ghcr.io/mgherbimalak30-cloud/campus-tasks:<tag>` + crée la GitHub Release affichant le digest SHA256.
  3. `deploy-staging` (`needs: publish-ghcr`) : effectue un `sparse-checkout` du seul fichier `docker-compose.prod.yml` (`test ! -f Dockerfile`), exécute `docker compose pull` + `up -d --no-build`, vérifie le digest SHA256 et teste `GET /health` + `GET /info`.
- **Preuve réelle sur tag `v1.1.0`** : [Run #3 (`event=push`)](https://github.com/mgherbimalak30-cloud/campus-tasks/actions/runs/46339644446).
