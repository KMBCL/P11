"""Tests unitaires de ``show_welcome`` : page welcome d'un club.

- La fonction est appelée directement, sans client HTTP ni ``server.py``.
- Elle lit les JSON à chaque appel : ils sont écrits dans ``tmp_path`` et le
  répertoire courant y est déplacé (chemins relatifs ``data/...``).
- ``test_request_context`` simule une requête en cours de la mini-application
  de test : ``flash``, ``url_for`` et ``render_template`` en ont besoin.
- Les messages flash se lisent dans ce même contexte.
"""
import json

import pytest
from flask import get_flashed_messages

from helpers import create_test_app
from services.show_welcome import show_welcome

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


def test_show_welcome_for_unknown_club_redirects_to_index_with_message():
    """Club inconnu : redirection (302) vers l'accueil, avec le message
    « Unknown club. » en flash.
    """
    with create_test_app().test_request_context():
        response = show_welcome("Unknown Club")

        assert response.status_code == 302
        assert response.location == "/"
        assert get_flashed_messages() == ["Unknown club."]


def test_show_welcome_for_known_club_renders_upcoming_competitions_only():
    """Club connu : la page welcome du club est rendue, avec les
    compétitions à venir et sans les compétitions passées.
    """
    with create_test_app().test_request_context():
        page = show_welcome("Club A")

    assert "Welcome, a@example.com" in page
    assert "Compet 1" in page
    assert "Old Compet" not in page
