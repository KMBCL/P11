"""Tests des types des données JSON du projet (quantités en nombres)."""
from pathlib import Path

from services.clubs import load_clubs
from services.competitions import load_competitions

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
CLUBS_FILE = DATA_DIR / "clubs.json"


def test_clubs_json_points_are_integers():
    """Les points de chaque club de ``clubs.json`` sont des entiers."""
    clubs = load_clubs(str(CLUBS_FILE))

    assert all(type(club["points"]) is int for club in clubs)


def test_competitions_json_number_of_places_are_integers():
    """Les places des compétitions de ``competitions.json`` sont entières."""
    competitions = load_competitions(str(DATA_DIR / "competitions.json"))

    assert all(
        type(competition["numberOfPlaces"]) is int
        for competition in competitions
    )
