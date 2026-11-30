# Image de base officielle explicite et légère (Python 3.12 sur Debian Bookworm slim)
FROM python:3.12.8-slim-bookworm

ARG APP_VERSION=1.0.0

# Métadonnées OCI (dont source GitHub pour lier automatiquement le package GHCR au dépôt public)
LABEL org.opencontainers.image.title="Campus Tasks API" \
      org.opencontainers.image.description="API Flask de gestion de tâches étudiantes" \
      org.opencontainers.image.source="https://github.com/mgherbimalak30-cloud/campus-tasks" \
      org.opencontainers.image.version="${APP_VERSION}"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8080 \
    APP_VERSION=${APP_VERSION}

WORKDIR /app

# Création préalable d'un utilisateur et groupe système dédiés (non-root)
RUN groupadd --system appgroup \
    && useradd --system --gid appgroup --create-home --home-dir /home/appuser appuser

# Copie isolée des dépendances pour maximiser le cache des couches Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie uniquement du code applicatif avec droits restreints
COPY --chown=appuser:appgroup app/ ./app/

# Passage à l'utilisateur non-root avant exposition et démarrage
USER appuser

EXPOSE 8080

# Vérification automatique de l'état de santé du conteneur sur GET /health
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import os, sys, urllib.request; port = os.getenv('PORT', '8080'); sys.exit(0 if urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=2).status == 200 else 1)"

# Serveur WSGI de production Gunicorn lié à 0.0.0.0:${PORT}
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 2 --threads 2 --access-logfile - app.app:app"]
