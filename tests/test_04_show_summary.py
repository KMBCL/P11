"""Tests de show_summary : login d'un club par son email."""
import pytest

from helpers import create_test_app
from show_summary import show_summary
from werkzeug.test import TestResponse

CLUBS = [{"name": "Club A", "email": "a@example.com", "points": 10}]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 5},
    {"name": "Old Compet", "date": "2020-03-27 10:00:00", "numberOfPlaces": 5},
]
ERROR_MESSAGE = "Invalid email address."


def _submit_email(email: str, follow_redirects: bool = True):
    """Soumet ``email`` à une route qui appelle ``show_summary``."""
    app = create_test_app()

    @app.route("/showSummary", methods=["POST"])
    def summary():
        """Appelle la fonction testée avec des données isolées."""
        return show_summary(CLUBS, COMPETITIONS)

    return app.test_client().post(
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
def test_refused_email_redirects_to_index_with_error(email: str):
    """Un email vide, invalide ou inconnu renvoie à l'accueil avec l'erreur."""
    _assert_redirected_to_index_with_error(_submit_email(email))


def test_valid_known_email_shows_welcome_page():
    """Un email valide et connu affiche la page welcome du club."""
    response = _submit_email("a@example.com")

    page = response.get_data(as_text=True)
    assert response.request.path == "/showSummary"
    assert response.status_code == 200
    assert "Welcome, a@example.com" in page
    assert ERROR_MESSAGE not in page


def test_welcome_page_hides_past_competitions():
    """Une compétition passée n'apparaît pas sur la page welcome.

    « Passée » se juge à l'heure de la machine qui héberge le serveur :
    ``Old Compet`` (2020) l'est, quelle que soit la date d'exécution.
    """
    page = _submit_email("a@example.com").get_data(as_text=True)

    assert "Old Compet" not in page
