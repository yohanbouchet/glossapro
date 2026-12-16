"""Accès à la base de données.

Fichier : app/src/translation_service/repository.py
Rôle : seul endroit du service qui parle à PostgreSQL.
Utilise : psycopg et la table « translations ».
Utilisé par : app.py.
"""

import psycopg

# Au-delà de 3 secondes sans réponse, on échoue : une requête ne doit pas
# rester bloquée parce que la base est en panne.
CONNECT_TIMEOUT_SECONDS = 3


class TranslationRepository:
    """Lit et enregistre des traductions."""

    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    def _connect(self) -> psycopg.Connection:
        return psycopg.connect(
            self._database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS
        )

    def ping(self) -> None:
        """Vérifie que la base répond ; lève une erreur sinon."""
        with self._connect() as connection:
            connection.execute("SELECT 1")

    def find(self, source: str, target: str, text: str) -> str | None:
        """Cherche une traduction connue."""
        # Sécurité : les « %s » sont remplis par psycopg, jamais par nous.
        # C'est la protection contre l'injection SQL.
        with self._connect() as connection:
            row = connection.execute(
                "SELECT translated_text FROM translations"
                " WHERE source_lang = %s AND target_lang = %s"
                " AND source_text = %s",
                (source, target, text),
            ).fetchone()
        return row[0] if row else None

    def save(self, source: str, target: str, text: str, result: str) -> None:
        """Ajoute une traduction, ou remplace celle qui existe déjà."""
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO translations"
                " (source_lang, target_lang, source_text, translated_text)"
                " VALUES (%s, %s, %s, %s)"
                " ON CONFLICT (source_lang, target_lang, source_text)"
                " DO UPDATE SET translated_text = EXCLUDED.translated_text",
                (source, target, text, result),
            )
