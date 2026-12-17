"""Réglages du serveur web gunicorn.

Fichier : app/src/translation_service/gunicorn_conf.py
Rôle : adresse d'écoute, nombre de processus et format des logs.
Utilise : les variables d'environnement écrites par Ansible.
Utilisé par : le service systemd installé par le rôle python_app.
"""

import os

wsgi_app = "translation_service.app:create_app()"
bind = os.environ.get("LISTEN_ADDRESS", "127.0.0.1:8080")
workers = int(os.environ.get("WORKERS", "2"))

# Logs en JSON, une ligne par requête, faciles à chercher dans Loki.
# Sécurité : %(U)s est le chemin SANS les paramètres. Ils contiennent le
# texte à traduire, qui peut être confidentiel.
accesslog = "-"
access_log_format = (
    '{"method":"%(m)s","path":"%(U)s","status":%(s)s,"duration_ms":%(M)s}'
)
