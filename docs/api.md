# Spécification de l'API — Campus Tasks

## Routes HTTP exposées par `app/app.py`

| Méthode | Route | Description | Réponse nominale |
| :---: | :--- | :--- | :--- |
| `GET` | `/health` | Sonde de santé (exécute `SELECT 1` sur PostgreSQL si `DB_HOST` est défini) | `200 OK` : `{"database":"connected","status":"ok","version":"1.1.0"}` (ou `{"status":"ok"}` en test unitaire sans DB ; `503` si DB injoignable) |
| `GET` | `/info` | Métadonnées du service et version déployée | `200 OK` : `{"database_configured":true,"service":"campus-tasks","version":"1.1.0"}` |
| `GET` | `/tasks` | Liste ordonnée des tâches enregistrées dans PostgreSQL | `200 OK` : `{"tasks":[{"id":1,"title":"...","done":false,"created_at":"..."}]}` |
| `POST` | `/tasks` | Création d'une tâche dans PostgreSQL (`{"title":"...","done":false}`) | `201 Created` avec l'objet créé, ou `400 Bad Request` si `title` est vide |
