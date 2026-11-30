#!/usr/bin/env bash
set -euo pipefail

# Se placer à la racine du dépôt quelle que soit la commande d'appel
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "=== [1/4] Vérification de l'environnement Python ==="
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERREUR : python3 est introuvable dans le PATH." >&2
    exit 1
fi

VENV_DIR="${ROOT_DIR}/.venv"
if [[ "${CI:-false}" == "true" ]]; then
    PYTHON_BIN="python3"
    PIP_BIN="python3 -m pip"
    echo "Exécution en environnement CI : utilisation de $(command -v python3)"
elif [[ -x "${VENV_DIR}/bin/python" ]]; then
    PYTHON_BIN="${VENV_DIR}/bin/python"
    PIP_BIN="${VENV_DIR}/bin/pip"
    echo "Environnement virtuel détecté : ${VENV_DIR}"
else
    echo "Création de l'environnement virtuel local dans ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
    PYTHON_BIN="${VENV_DIR}/bin/python"
    PIP_BIN="${VENV_DIR}/bin/pip"
fi

"${PYTHON_BIN}" --version

echo "=== [2/4] Vérification et installation des dépendances ==="
for req_file in requirements.txt requirements-dev.txt; do
    if [[ ! -f "${req_file}" ]]; then
        echo "ERREUR : fichier de dépendances manquant : ${req_file}" >&2
        exit 1
    fi
done

if ! "${PYTHON_BIN}" -c "import flask, gunicorn, psycopg, pytest" >/dev/null 2>&1; then
    echo "Installation des dépendances depuis requirements.txt et requirements-dev.txt..."
    ${PIP_BIN} install --quiet -r requirements.txt -r requirements-dev.txt
else
    echo "Synchronisation et vérification des dépendances..."
    ${PIP_BIN} install --quiet -r requirements.txt -r requirements-dev.txt 2>/dev/null || {
        echo "Mode hors-ligne détecté : utilisation des paquets installés."
    }
fi

"${PYTHON_BIN}" -c "import importlib.metadata as m; print(f'Versions actives : Flask=={m.version(\"flask\")}, gunicorn=={m.version(\"gunicorn\")}, psycopg=={m.version(\"psycopg\")}, pytest=={m.version(\"pytest\")}')"

echo "=== [3/4] Préparation du dossier de rapports ==="
REPORT_DIR="${ROOT_DIR}/reports"
REPORT_FILE="${REPORT_DIR}/junit.xml"
mkdir -p "${REPORT_DIR}"

echo "=== [4/4] Exécution des tests fonctionnels Pytest ==="
export PYTHONPATH="${ROOT_DIR}"
"${PYTHON_BIN}" -m pytest "${PYTEST_TARGET:-tests}" -v --junitxml="${REPORT_FILE}"

if [[ ! -s "${REPORT_FILE}" ]]; then
    echo "ERREUR : le rapport de tests ${REPORT_FILE} n'a pas été généré." >&2
    exit 1
fi

echo "SUCCÈS : Tous les tests sont passés. Rapport XML généré : reports/junit.xml"
exit 0
