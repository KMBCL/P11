"""Outils partagés par les tests."""
from pathlib import Path

from flask import Flask, render_template

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def create_test_app():
    """Crée une mini-application Flask isolée pour les tests.

    Elle utilise les vrais templates du projet et expose la route ``index``
    (page ``index.html``), ainsi que des routes factices ``logout`` et
    ``book`` dont ``welcome.html`` construit les liens. Le test y ajoute ses
    propres routes, sans toucher à ``server.py``.
    """
    app = Flask(__name__, template_folder=str(TEMPLATES_DIR))
    app.secret_key = "test"

    @app.route("/")
    def index():
        """Page d'accueil."""
        return render_template("index.html")

    @app.route("/logout")
    def logout():
        """Route factice, nécessaire aux liens de ``welcome.html``."""
        return ""

    @app.route("/book/<competition>/<club>")
    def book(competition: str, club: str):
        """Route factice, nécessaire aux liens de ``welcome.html``."""
        return ""

    return app
