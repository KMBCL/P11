"""Tests du login d'un club par son email (route ``/showSummary``).

Les tests passent par le vrai ``server``, sur des copies temporaires des
fichiers JSON (fixture ``server`` du ``conftest.py``, alimentée par
``CLUBS`` et ``COMPETITIONS``) : le login redirige vers sa route
``welcome``. Le dernier test vérifie le câblage de la route sur les vrais
fichiers du projet.
"""
import importlib
from pathlib import Path
from types import ModuleType

import pytest

from werkzeug.test import TestResponse

PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
CLUBS = [{"name": "Club A", "email": "a@example.com", "points": 10}]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 5},
    {"name": "Old Compet", "date": "2020-03-27 10:00:00", "numberOfPlaces": 5},
]
ERROR_MESSAGE = "Invalid email address."


def _submit_email(server: ModuleType, email: str, follow_redirects=True):
    """Soumet ``email`` au formulaire de login (``/showSummary``)."""
    return server.app.test_client().post(
        "/showSummary",
        data={"email": email},
        follow_redirects=follow_redirects,
    )


def _assert_redirected_to_index_with_error(response: TestResponse):
    """Vérifie la redirection vers l'accueil avec le message d'erreur."""
    assert response.request.path == "/"
    assert response.status_code == 200
    assert ERROR_MESSAGE in response.get_data(as_text=True)


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("", id="empty"),
        pytest.param("not-an-email", id="invalid"),
        pytest.param("unknown@example.com", id="valid_unknown"),
    ],
)
def test_refused_email_redirects_to_index_with_error(
    server: ModuleType, email: str
):
    """Un email vide, invalide ou inconnu renvoie à l'accueil avec l'erreur."""
    _assert_redirected_to_index_with_error(_submit_email(server, email))


def test_valid_known_email_redirects_to_club_welcome_page(server: ModuleType):
    """Un email valide et connu redirige vers la page welcome du club (GET,
    code 200) : rafraîchir la page ne renvoie pas le login.
    """
    response = _submit_email(server, "a@example.com")

    page = response.get_data(as_text=True)
    assert response.request.path == "/welcome/Club A"
    assert response.status_code == 200
    assert "Welcome, a@example.com" in page
    assert ERROR_MESSAGE not in page


def test_welcome_page_hides_past_competitions(server: ModuleType):
    """Une compétition passée n'apparaît pas sur la page welcome.

    « Passée » se juge à l'heure de la machine qui héberge le serveur :
    ``Old Compet`` (2020) l'est, quelle que soit la date d'exécution.
    """
    page = _submit_email(server, "a@example.com").get_data(as_text=True)

    assert "Old Compet" not in page


def test_welcome_page_for_unknown_club_redirects_to_index_with_message(
    server: ModuleType,
):
    """Page welcome d'un club inconnu (URL tapée à la main) : redirection
    vers l'accueil (GET, code 200) avec le message « Unknown club. ».
    """
    response = server.app.test_client().get(
        "/welcome/Unknown Club", follow_redirects=True
    )

    assert response.request.path == "/"
    assert response.status_code == 200
    assert "Unknown club." in response.get_data(as_text=True)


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
