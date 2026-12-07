"""Test du câblage de la route /showSummary dans server.py."""
import importlib
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parent.parent


def test_server_show_summary_route_unknown_email_redirects_to_index(
    monkeypatch: pytest.MonkeyPatch,
):
    """La vraie application renvoie à l'accueil avec l'erreur.

    ``server.py`` charge ses JSON avec des chemins relatifs : on se place
    dans le dossier du projet avant de l'importer.
    """
    monkeypatch.chdir(PROJECT_DIR)
    server = importlib.import_module("server")

    response = server.app.test_client().post(
        "/showSummary",
        data={"email": "unknown@example.com"},
        follow_redirects=True,
    )

    assert response.request.path == "/"
    assert response.status_code == 200
    assert "Invalid email address." in response.get_data(as_text=True)
