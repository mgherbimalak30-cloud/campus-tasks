# Guide d'Installation et de Vérification Locale

## 1. Prérequis

- Environnement Linux ou **Ubuntu sous WSL2**
- **Git** >= 2.40
- **Python** >= 3.11 avec `venv` et `pip`
- **Docker Engine** et **Docker Compose v2** actifs

## 2. Récupération du dépôt et configuration `.env`

```bash
git clone https://github.com/mgherbimalak30-cloud/campus-tasks.git
cd campus-tasks
cp .env.example .env
```

> Le fichier `.env` est exclu du suivi Git par `.gitignore`. Adaptez `DB_PASSWORD` localement sans jamais commiter ce fichier.

## 3. Exécution locale des vérifications et tests (`scripts/check.sh`)

```bash
./scripts/check.sh
```

Ce script effectue automatiquement :
1. La détection ou création de l'environnement virtuel `.venv` (ou l'utilisation du Python CI lorsque `CI=true`).
2. La vérification et synchronisation de `requirements.txt` (`Flask==3.1.0`, `gunicorn==23.0.0`, `psycopg[binary]==3.2.13`) et `requirements-dev.txt` (`pytest==8.3.5`).
3. La création du dossier `reports/` et l'exécution des 5 tests fonctionnels Flask avec génération de `reports/junit.xml`.

## 4. Lancement de la stack complète (API + PostgreSQL 16)

```bash
docker compose up -d --build
docker compose ps
```

Vérifications fonctionnelles :
```bash
# 1. Santé applicative et connexion PostgreSQL
curl -i http://127.0.0.1:8081/health

# 2. Utilisateur non-root dans le conteneur API
docker compose exec api id
# Attendu : uid=999(appuser) gid=999(appgroup) groups=999(appgroup)

# 3. Absence d'exposition du port PostgreSQL sur l'hôte
docker inspect -f '{{json .HostConfig.PortBindings}}' campus-tasks-db-1
# Attendu : {}
```
