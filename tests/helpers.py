"""Outils partagés par les tests."""
from pathlib import Path

from flask import Flask, render_template

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def create_test_app():
    """Crée une mini-application Flask isolée pour les tests.

    - Utilise les vrais templates du projet.
    - Expose la route ``index`` (page ``index.html``).
    - Expose les routes factices ``logout`` et ``book``, nécessaires aux
      liens construits par ``welcome.html``, et ``clubsPoints``, nécessaire
      au lien de ``index.html``.
    - Initialise ``secret_key`` pour les messages flash (requis par Flask).
    - N'importe pas ``server.py`` : le test y ajoute ses propres routes.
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

    @app.route("/clubsPoints")
    def clubsPoints():
        """Route factice, nécessaire au lien de ``index.html``."""
        return ""

    return app
