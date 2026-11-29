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
def client():
    """Fournit un client de test Flask configuré en mode TESTING."""
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint_returns_http_200_and_ok_status(client):
    """Vérifie que GET /health répond HTTP 200 avec le JSON {'status': 'ok'}."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.mimetype == "application/json"
    assert response.get_json() == {"status": "ok"}


def test_health_endpoint_rejects_post_method(client):
    """Vérifie que POST /health est rejeté avec HTTP 405 Method Not Allowed."""
    response = client.post("/health")

    assert response.status_code == 405


def test_unknown_route_returns_http_404(client):
    """Vérifie qu'une route inexistante retourne bien HTTP 404."""
    response = client.get("/route-inexistante")

    assert response.status_code == 404
