# Livraison GHCR et Déploiement sans Reconstruction

## 1. Images immuables publiées sur GHCR

Package officiel : https://github.com/users/mgherbimalak30-cloud/packages/container/package/campus-tasks

| Tag Git / GHCR | Digest SHA256 immuable | GitHub Release |
| :---: | :--- | :--- |
| `v1.0.0` | `sha256:f18433dc10bc8465daf5c44eb478ddff5b91a2af69a72ced3732ec45a6173381` | [Release v1.0.0](https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.0.0) |
| `v1.0.1` | `sha256:a5cea8e379fc0802f2f823acc753638fca2c9c2eee823a601f427b86b3125d0b` | [Release v1.0.1](https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.0.1) |
| `v1.1.0` | `sha256:576383f4f7e082080dc7ba2206b64d121aa14cb25a550c8c8dcaceddef3a5805` | [Release v1.1.0](https://github.com/mgherbimalak30-cloud/campus-tasks/releases/tag/v1.1.0) |

## 2. Procédure de déploiement sans reconstruction

Le déploiement utilise exclusivement `docker-compose.prod.yml` qui ne contient aucune directive `build:` :

```bash
# 1. Sélectionner la version cible dans .env
sed -i 's/^IMAGE_TAG=.*/IMAGE_TAG=v1.1.0/' .env

# 2. Télécharger l'image pré-construite depuis GHCR
docker compose -f docker-compose.prod.yml pull

# 3. Démarrer la stack en interdisant toute construction locale
docker compose -f docker-compose.prod.yml up -d --no-build

# 4. Vérifier les conteneurs, le digest actif et la santé du service
docker compose -f docker-compose.prod.yml ps
docker inspect -f '{{.Image}}' campus-tasks-api-1
curl -i http://127.0.0.1:8081/health
curl -i http://127.0.0.1:8081/info
```

## 3. Création d'une nouvelle version (livraison automatique)

```bash
git switch main && git pull --ff-only origin main
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```
Le push du tag déclenche automatiquement le workflow `Release & Deploy GHCR`.
