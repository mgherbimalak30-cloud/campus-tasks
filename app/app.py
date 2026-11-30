import os
from flask import Flask, jsonify, request
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


def is_db_configured() -> bool:
    """Indique si la configuration PostgreSQL est fournie dans l'environnement."""
    return bool(os.getenv("DB_HOST"))


def get_db_connection():
    """Ouvre une connexion réelle à PostgreSQL via les variables d'environnement."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "campustasks"),
        user=os.getenv("DB_USER", "campus_user"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
        row_factory=dict_row,
    )


def ensure_tasks_table(conn) -> None:
    """Crée la table tasks si elle n'existe pas encore."""
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                done BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            """
        )
    conn.commit()


@app.get("/health")
def health():
    """Vérifie la santé du service (et la connexion PostgreSQL lorsqu'elle est configurée)."""
    if is_db_configured():
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1 AS ok;")
                    cur.fetchone()
            return jsonify(status="ok", database="connected", version=APP_VERSION), 200
        except psycopg.Error:
            return jsonify(status="error", database="unreachable", version=APP_VERSION), 503

    return jsonify(status="ok"), 200


@app.get("/info")
def info():
    """Retourne les informations de service et la version applicative déployée."""
    return jsonify(
        service="campus-tasks",
        version=APP_VERSION,
        database_configured=is_db_configured(),
    ), 200


@app.get("/tasks")
def list_tasks():
    """Liste les tâches stockées dans PostgreSQL."""
    if not is_db_configured():
        return jsonify(error="Database not configured"), 503

    with get_db_connection() as conn:
        ensure_tasks_table(conn)
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, done, created_at FROM tasks ORDER BY id ASC;")
            rows = cur.fetchall()
    return jsonify(tasks=rows), 200


@app.post("/tasks")
def create_task():
    """Crée une nouvelle tâche persistée dans PostgreSQL."""
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title", "")).strip()
    if not title:
        return jsonify(error="Field 'title' is required"), 400

    if not is_db_configured():
        return jsonify(error="Database not configured"), 503

    with get_db_connection() as conn:
        ensure_tasks_table(conn)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id, title, done, created_at;",
                (title, bool(payload.get("done", False))),
            )
            task = cur.fetchone()
        conn.commit()
    return jsonify(task), 201


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
