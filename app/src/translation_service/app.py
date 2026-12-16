"""API HTTP du service de traduction.

Fichier : app/src/translation_service/app.py
Rôle : reçoit les requêtes, vérifie les données, répond en JSON.
Utilise : config.py (réglages) et repository.py (base de données).
Utilisé par : gunicorn sur les serveurs, pytest dans les tests.
"""

import psycopg
from flask import Flask, Response, jsonify, request

from translation_service import __version__
from translation_service.config import load_database_url
from translation_service.repository import TranslationRepository

LANGUAGES = {"de", "en", "es", "fr"}
MAX_TEXT_LENGTH = 500
MAX_REQUEST_BYTES = 10_000


class InvalidRequestError(ValueError):
    """Les données envoyées par l'appelant ne sont pas acceptables."""


def read_field(data: object, name: str) -> str:
    """Renvoie un champ texte obligatoire, sans espaces autour."""
    value = data.get(name) if isinstance(data, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise InvalidRequestError(f"'{name}' is required")
    if len(value) > MAX_TEXT_LENGTH:
        raise InvalidRequestError(f"'{name}' is too long")
    return value.strip()


def read_language(data: object, name: str) -> str:
    """Renvoie un code de langue pris dans la liste autorisée."""
    language = read_field(data, name)
    if language not in LANGUAGES:
        raise InvalidRequestError(f"'{name}' is not supported")
    return language


def create_app(repository: TranslationRepository | None = None) -> Flask:
    """Construit l'application.

    Les tests passent un faux dépôt de données ; en production, le vrai
    est créé ici à partir des réglages du serveur.
    """
    # CSRF : une attaque qui profite du cookie de session d'un visiteur. Cette
    # API interne n'a ni cookie ni session : l'alerte ne s'applique pas.
    app = Flask(__name__)  # NOSONAR
    # Sécurité : une requête trop grosse est refusée (code 413).
    app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_BYTES
    store = repository or TranslationRepository(load_database_url())

    @app.get("/health")
    def health() -> Response:
        """Le service est-il démarré, et dans quelle version ?"""
        return jsonify(status="ok", version=__version__)

    @app.get("/ready")
    def ready() -> Response:
        """Le service peut-il travailler, base de données comprise ?"""
        store.ping()
        return jsonify(status="ready")

    @app.get("/translations")
    def find_translation() -> Response | tuple[Response, int]:
        """Renvoie une traduction connue, ou le code 404."""
        data = request.args.to_dict()
        source = read_language(data, "source")
        target = read_language(data, "target")
        text = read_field(data, "text")
        result = store.find(source, target, text)
        if result is None:
            return jsonify(error="translation not found"), 404
        return jsonify(translation=result)

    @app.post("/translations")
    def save_translation() -> tuple[Response, int]:
        """Enregistre une traduction."""
        data = request.get_json()
        source = read_language(data, "source")
        target = read_language(data, "target")
        text = read_field(data, "text")
        result = read_field(data, "translation")
        store.save(source, target, text, result)
        return jsonify(status="saved"), 201

    @app.errorhandler(InvalidRequestError)
    def invalid_request(error: InvalidRequestError) -> tuple[Response, int]:
        """Données refusées : code 400, avec la raison."""
        return jsonify(error=str(error)), 400

    @app.errorhandler(psycopg.Error)
    def database_error(error: psycopg.Error) -> tuple[Response, int]:
        """Base en panne : code 503.

        Sécurité : le log garde le type d'erreur seulement. Le détail peut
        contenir l'adresse de la base ou le texte confidentiel d'un client.
        """
        app.logger.error("database error: %s", type(error).__name__)
        return jsonify(error="database unavailable"), 503

    return app
