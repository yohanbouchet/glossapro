"""Unit tests de l'API et de la page web.

Fichier : app/tests/unit/test_app.py
Rôle : vérifie chaque réponse du service, sans base de données.
Utilise : un faux dépôt de données, gardé en mémoire.
Utilisé par : pytest, en local et dans le pipeline.
"""

import psycopg
import pytest

from translation_service.app import LANGUAGES, create_app
from translation_service.config import ConfigError

HELLO = {"source": "en", "target": "fr", "text": "hello"}


class FakeRepository:
    """Remplace PostgreSQL pendant les tests."""

    def __init__(self) -> None:
        self.rows = {}

    def ping(self) -> None:
        """La fausse base répond toujours."""

    def find(self, source, target, text):
        return self.rows.get((source, target, text))

    def save(self, source, target, text, result) -> None:
        self.rows[(source, target, text)] = result


class BrokenRepository(FakeRepository):
    """Simule une base en panne."""

    def ping(self) -> None:
        raise psycopg.OperationalError("password=secret host=db")


@pytest.fixture
def client():
    return create_app(FakeRepository()).test_client()


def test_health_gives_the_version(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert response.json["version"]


def test_ready_when_database_answers(client):
    assert client.get("/ready").status_code == 200


def test_database_failure_is_reported_without_details(caplog):
    broken = create_app(BrokenRepository()).test_client()
    response = broken.get("/ready")
    assert response.status_code == 503
    assert response.json == {"error": "database unavailable"}
    # Le mot de passe ne doit apparaître ni dans la réponse ni dans le log.
    assert "secret" not in caplog.text


def test_saved_translation_can_be_read(client):
    created = client.post(
        "/translations", json={**HELLO, "translation": "bonjour"}
    )
    assert created.status_code == 201
    found = client.get("/translations", query_string=HELLO)
    assert found.json == {"translation": "bonjour"}


def test_unknown_translation_gives_404(client):
    response = client.get("/translations", query_string=HELLO)
    assert response.status_code == 404


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"text": ""}, "'text' is required"),
        ({"text": 12}, "'text' is required"),
        ({"text": "a" * 501}, "'text' is too long"),
        ({"target": "xx"}, "'target' is not supported"),
    ],
    ids=["empty", "not-a-text", "too-long", "unknown-language"],
)
def test_invalid_data_is_refused(client, change, message):
    body = {**HELLO, "translation": "bonjour", **change}
    response = client.post("/translations", json=body)
    assert response.status_code == 400
    assert response.json == {"error": message}


def test_body_must_be_a_json_object(client):
    response = client.post("/translations", json=["hello"])
    assert response.status_code == 400


def test_too_large_request_is_refused(client):
    body = {**HELLO, "translation": "a" * 20_000}
    assert client.post("/translations", json=body).status_code == 413


def test_page_shows_the_translation_after_saving(client):
    form = {**HELLO, "translation": "<b>bonjour</b>"}
    response = client.post("/", data=form, follow_redirects=True)
    assert response.status_code == 200
    # Le HTML du texte est neutralisé : affiché, jamais interprété.
    assert "&lt;b&gt;bonjour&lt;/b&gt;" in response.text


def test_page_offers_every_language(client):
    page = client.get("/").text
    assert all(f'<option value="{code}"' in page for code in LANGUAGES)


def test_browser_protections_are_sent(client):
    headers = client.get("/").headers
    assert "default-src 'none'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"


def test_service_refuses_to_start_without_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ConfigError):
        create_app()
