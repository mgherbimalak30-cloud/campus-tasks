# Procédure et Preuves Réelles du Rollback

## 1. Principe du Rollback

Lorsqu'une version déployée présente une régression, le retour arrière consiste à **pointer `IMAGE_TAG` vers le tag immuable précédent déjà publié sur GHCR**, sans jamais recompiler ni reconstruire l'image localement (`--no-build`), tout en conservant intact le volume PostgreSQL `campus_tasks_pgdata`.

## 2. Commandes exactes de Rollback (exemple `v1.0.1` -> `v1.0.0`)

```bash
# 1. Revenir au tag stable v1.0.0 dans .env
sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=v1.0.0/' .env

# 2. Récupérer l'image v1.0.0 depuis GHCR et recréer uniquement le conteneur api
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d --no-build

# 3. Vérifier le retour à v1.0.0, le digest SHA256 d'origine et la persistance SQL
docker inspect -f '{{.Config.Image}} -> {{.Image}}' campus-tasks-api-1
curl -s http://127.0.0.1:8081/health
curl -s http://127.0.0.1:8081/info
curl -s http://127.0.0.1:8081/tasks
```

## 3. Journal chronologique réel exécuté lors de la validation

| Étape | Version active | Digest SHA256 du conteneur `campus-tasks-api-1` | Réponse `GET /health` |
| :--- | :---: | :--- | :--- |
| 1. État initial | `v1.0.0` | `sha256:f18433dc10bc8465daf5c44eb478ddff5b91a2af69a72ced3732ec45a6173381` | `{"database":"connected","status":"ok","version":"1.0.0"}` |
| 2. Déploiement nouvelle version | `v1.0.1` | `sha256:a5cea8e379fc0802f2f823acc753638fca2c9c2eee823a601f427b86b3125d0b` | `{"database":"connected","status":"ok","version":"1.0.1"}` |
| 3. Rollback sans rebuild | `v1.0.0` | `sha256:f18433dc10bc8465daf5c44eb478ddff5b91a2af69a72ced3732ec45a6173381` | `{"database":"connected","status":"ok","version":"1.0.0"}` |

Preuves d'absence de reconstruction :
- `docker-compose.prod.yml` est dépourvu de section `build:` et invoqué avec `--no-build`.
- Le digest SHA256 et la date de création (`2026-11-30T01:11:39Z`) de l'image `v1.0.0` après rollback sont strictement identiques à l'image initiale publiée par GitHub Actions.
- Le conteneur `campus-tasks-db-1` n'a subi aucune interruption ni perte des enregistrements de la table `tasks`.
