"""Réglages du service.

Fichier : app/src/translation_service/config.py
Rôle : lit les réglages dans les variables d'environnement.
Utilise : l'environnement du serveur, rempli par Ansible.
Utilisé par : app.py.
"""

import os


class ConfigError(RuntimeError):
    """Un réglage obligatoire est absent."""


def load_database_url() -> str:
    """Renvoie l'adresse de la base, ou refuse de démarrer sans elle.

    Sécurité : aucune valeur par défaut, donc aucun mot de passe dans le
    code ; le message d'erreur ne montre jamais la valeur.
    """
    database_url = os.environ.get("DATABASE_URL", "")
    if not database_url:
        raise ConfigError("DATABASE_URL is required")
    return database_url
