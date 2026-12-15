"""Tests des types des données JSON du projet : quantités en nombres."""
from pathlib import Path

from clubs import load_clubs
from competitions import load_competitions

PROJECT_DIR = Path(__file__).resolve().parent.parent


def test_clubs_json_points_are_integers():
    """Les points de chaque club de ``clubs.json`` sont des entiers."""
    clubs = load_clubs(str(PROJECT_DIR / "clubs.json"))

    assert all(type(club["points"]) is int for club in clubs)


def test_competitions_json_number_of_places_are_integers():
    """Les places des compétitions de ``competitions.json`` sont entières."""
    competitions = load_competitions(str(PROJECT_DIR / "competitions.json"))

    assert all(
        type(competition["numberOfPlaces"]) is int
        for competition in competitions
    )
