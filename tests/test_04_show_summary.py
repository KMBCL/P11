"""Tests de show_summary : login d'un club par son email."""
from helpers import create_test_app
from show_summary import show_summary
from werkzeug.test import TestResponse

CLUBS = [{"name": "Club A", "email": "a@example.com", "points": "10"}]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": "5"}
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


def test_empty_email_redirects_to_index_with_error():
    """Un email vide renvoie à l'accueil avec le message d'erreur."""
    _assert_redirected_to_index_with_error(_submit_email(""))


def test_invalid_email_redirects_to_index_with_error():
    """Un email invalide renvoie à l'accueil avec le message d'erreur."""
    _assert_redirected_to_index_with_error(_submit_email("not-an-email"))


def test_valid_unknown_email_redirects_to_index_with_error():
    """Un email valide mais inconnu renvoie à l'accueil avec l'erreur."""
    response = _submit_email("unknown@example.com")

    _assert_redirected_to_index_with_error(response)


def test_valid_known_email_shows_welcome_page():
    """Un email valide et connu affiche la page welcome du club."""
    response = _submit_email("a@example.com")

    page = response.get_data(as_text=True)
    assert response.request.path == "/showSummary"
    assert response.status_code == 200
    assert "Welcome, a@example.com" in page
    assert ERROR_MESSAGE not in page
