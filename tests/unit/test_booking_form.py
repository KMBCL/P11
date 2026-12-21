"""Tests unitaires de ``show_booking_form`` : formulaire de réservation.

- La fonction est appelée directement, sans client HTTP ni ``server.py``.
- Elle lit les JSON à chaque appel : ils sont écrits dans ``tmp_path`` et le
  répertoire courant y est déplacé (chemins relatifs ``data/...``).
- ``test_request_context`` simule une requête en cours de la mini-application
  de test : ``flash``, ``url_for`` et ``render_template`` en ont besoin.
- Les messages flash se lisent dans ce même contexte.
"""

import json

import pytest
from flask import Flask, get_flashed_messages

from helpers import create_test_app
from services.show_booking_form import show_booking_form

CLUBS = [{"name": "Club A", "email": "a@example.com", "points": 10}]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 25},
    {"name": "Old Compet", "date": "2020-03-27 10:00:00", "numberOfPlaces": 25},
]


@pytest.fixture(autouse=True)
def json_data(tmp_path, monkeypatch):
    """Écrit les JSON de test dans ``tmp_path/data`` et s'y place."""
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "clubs.json").write_text(
        json.dumps({"clubs": CLUBS}), encoding="utf-8"
    )
    (tmp_path / "data" / "competitions.json").write_text(
        json.dumps({"competitions": COMPETITIONS}), encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def app() -> Flask:
    """Mini-application de test, avec une route ``welcome`` factice.

    ``welcome`` est la cible des redirections de ``show_booking_form``.
    """
    app = create_test_app()

    @app.route("/welcome/<club>")
    def welcome(club: str):
        """Route factice, cible des redirections vers la page du club."""
        return ""

    return app


@pytest.mark.parametrize(
    ("competition_name", "club_name", "expected_location", "message"),
    [
        pytest.param(
            "Compet 1",
            "Unknown Club",
            "/",
            "Unknown club.",
            id="unknown_club",
        ),
        pytest.param(
            "Unknown Compet",
            "Club A",
            "/welcome/Club%20A",
            "Unknown competition.",
            id="unknown_competition",
        ),
        pytest.param(
            "Old Compet",
            "Club A",
            "/welcome/Club%20A",
            "This competition is over.",
            id="past_competition",
        ),
    ],
)
def test_show_booking_form_refused_redirects_with_message(
    app: Flask,
    competition_name: str,
    club_name: str,
    expected_location: str,
    message: str,
):
    """Refus : redirection (302) vers l'accueil pour un club inconnu, vers
    la page welcome du club sinon, avec le message du refus en flash.
    """
    with app.test_request_context():
        response = show_booking_form(competition_name, club_name)

        assert response.status_code == 302
        assert response.location == expected_location
        assert get_flashed_messages() == [message]


def test_show_booking_form_renders_form_for_known_club_and_upcoming_competition(
    app: Flask,
):
    """Club connu et compétition à venir : le formulaire de réservation est
    rendu avec les noms du club et de la compétition.
    """
    with app.test_request_context():
        page = show_booking_form("Compet 1", "Club A")

    assert 'name="club" value="Club A"' in page
    assert 'name="competition" value="Compet 1"' in page
