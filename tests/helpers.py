"""Outils partagés par les tests."""
from pathlib import Path

from flask import Flask, render_template

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def create_test_app():
    """Crée une mini-application Flask isolée pour les tests.

    Elle utilise les vrais templates du projet et expose la route ``index``
    (page ``index.html``). Le test y ajoute ses propres routes, sans toucher
    à ``server.py``.
    """
    app = Flask(__name__, template_folder=str(TEMPLATES_DIR))
    app.secret_key = "test"

    @app.route("/")
    def index():
        """Page d'accueil."""
        return render_template("index.html")

    return app
