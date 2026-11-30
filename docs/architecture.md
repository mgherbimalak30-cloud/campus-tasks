# Architecture Technique — Campus Tasks

## 1. Vue d'ensemble des composants

L'application repose sur une architecture conteneurisée à deux services orchestrés par Docker Compose :

1. **Service applicatif `api` (Python 3.12.8 / Flask 3.1.0 / Gunicorn 23.0.0)** :
   - Basé sur l'image officielle minimale `python:3.12.8-slim-bookworm`.
   - S'exécute sous l'utilisateur système non privilégié `appuser` (`uid=999`, groupe `appgroup`), sans droits root.
   - Expose le port interne `8080` publié sur `127.0.0.1:8081` (`${API_HOST_PORT:-8081}:${PORT:-8080}`).
   - Intègre un `HEALTHCHECK` natif interrogeant `http://127.0.0.1:${PORT}/health` toutes les 15 secondes.

2. **Service base de données `db` (`postgres:16-alpine`)** :
   - Communique avec `api` uniquement via la résolution DNS interne Docker sur le nom de service **`db`** (`5432/tcp`).
   - **Aucun port n'est publié sur la machine hôte** (`PortBindings={}`), garantissant l'isolation réseau de la base.
   - Stocke ses fichiers dans le volume Docker nommé **`campus_tasks_pgdata`** monté sur `/var/lib/postgresql/data`.
   - Intègre un `HEALTHCHECK` basé sur `pg_isready -U "${POSTGRES_USER}" -d "${POSTGRES_DB}"`.

## 2. Séquence de démarrage et résilience

```mermaid
sequenceDiagram
    participant Compose as Docker Compose
    participant DB as Conteneur db (PostgreSQL 16)
    participant API as Conteneur api (Flask/Gunicorn)
    participant User as Client HTTP

    Compose->>DB: Démarrage + montage volume campus_tasks_pgdata
    loop Healthcheck toutes les 5s
        DB->>DB: pg_isready -U campus_user -d campustasks
    end
    DB-->>Compose: Statut = service_healthy
    Compose->>API: Démarrage autorisé (depends_on: service_healthy)
    User->>API: GET :8081/health
    API->>DB: SELECT 1 AS ok (psycopg sur db:5432)
    DB-->>API: 1
    API-->>User: HTTP 200 {"database":"connected","status":"ok","version":"1.1.0"}
```

## 3. Séparation Développement vs Production

- **`docker-compose.yml`** : Inclut `build: context: .` pour le développement et les tests d'intégration locaux.
- **`docker-compose.prod.yml`** : Supprime toute section `build:` et utilise uniquement `image: ghcr.io/mgherbimalak30-cloud/campus-tasks:${IMAGE_TAG}` afin de garantir qu'aucune reconstruction locale n'ait lieu lors du déploiement ou d'un rollback.
