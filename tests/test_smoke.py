"""Tests fonctionnels réels de l'API Flask Campus Tasks."""

from pathlib import Path
import sys

import pytest

# Garantir la résolution du module applicatif même lorsque la commande `pytest`
# est invoquée directement sans `PYTHONPATH=.` (comme dans GitHub Actions CI).
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.app import app


@pytest.fixture()
def client(monkeypatch):
    """Fournit un client de test Flask isolé (sans DB externe requise pour les tests unitaires)."""
    monkeypatch.delenv("DB_HOST", raising=False)
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint_returns_http_200_and_ok_status(client):
    """Vérifie que GET /health répond HTTP 200 avec le JSON {'status': 'ok'}."""
    response = client.get("/health")

    assert response.status_code == 201  # Echec volontaire pour demo CI
    assert response.mimetype == "application/json"
    assert response.get_json() == {"status": "ok"}


def test_info_endpoint_returns_service_metadata(client):
    """Vérifie que GET /info expose le nom du service et sa version."""
    response = client.get("/info")

    assert response.status_code == 201  # Echec volontaire pour demo CI
    data = response.get_json()
    assert data["service"] == "campus-tasks"
    assert "version" in data
    assert data["database_configured"] is False


def test_create_task_validates_missing_title(client):
    """Vérifie que POST /tasks rejette une requête sans titre avec HTTP 400."""
    response = client.post("/tasks", json={"title": "   "})

    assert response.status_code == 400
    assert "title" in response.get_json()["error"]


def test_health_endpoint_rejects_post_method(client):
    """Vérifie que POST /health est rejeté avec HTTP 405 Method Not Allowed."""
    response = client.post("/health")

    assert response.status_code == 405


def test_unknown_route_returns_http_404(client):
    """Vérifie qu'une route inexistante retourne bien HTTP 404."""
    response = client.get("/route-inexistante")

    assert response.status_code == 404
