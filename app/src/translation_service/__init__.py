"""Service de traduction de démonstration.

Fichier : app/src/translation_service/__init__.py
Rôle : déclare le paquet Python et donne sa version.
Utilise : la version écrite dans pyproject.toml au moment du build.
Utilisé par : app.py, qui l'affiche sur /health.
"""

from importlib.metadata import version

__version__ = version("translation-service")
