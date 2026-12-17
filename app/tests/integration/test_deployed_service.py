"""Integration tests du service installé.

Fichier : app/tests/integration/test_deployed_service.py
Rôle : vérifie que le service et PostgreSQL fonctionnent ENSEMBLE, sur un
       serveur configuré par Ansible. Aucun élément n'est simulé.
Utilise : SERVICE_URL et EXPECTED_VERSION, données par le pipeline.
Utilisé par : le job « integration » du pipeline.
"""

import os

import pytest
import requests

TIMEOUT_SECONDS = 5


@pytest.fixture(scope="session")
def service_url():
    return os.environ["SERVICE_URL"]


def test_expected_version_is_installed(service_url):
    response = requests.get(f"{service_url}/health", timeout=TIMEOUT_SECONDS)
    assert response.json()["version"] == os.environ["EXPECTED_VERSION"]


def test_service_reaches_the_database(service_url):
    response = requests.get(f"{service_url}/ready", timeout=TIMEOUT_SECONDS)
    assert response.status_code == 200


# Un texte simple, des accents, et une tentative d'injection SQL : les trois
# doivent être enregistrés puis relus à l'identique.
@pytest.mark.parametrize(
    "translation",
    ["Bonjour", "Où est la forêt ?", "'); DROP TABLE translations;--"],
)
def test_translation_is_stored_and_read_back(service_url, translation):
    query = {"source": "en", "target": "fr", "text": f"test: {translation}"}
    created = requests.post(
        f"{service_url}/translations",
        json={**query, "translation": translation},
        timeout=TIMEOUT_SECONDS,
    )
    assert created.status_code == 201
    found = requests.get(
        f"{service_url}/translations", params=query, timeout=TIMEOUT_SECONDS
    )
    assert found.json() == {"translation": translation}


def test_unknown_translation_gives_404(service_url):
    query = {"source": "en", "target": "de", "text": "never saved"}
    response = requests.get(
        f"{service_url}/translations", params=query, timeout=TIMEOUT_SECONDS
    )
    assert response.status_code == 404
