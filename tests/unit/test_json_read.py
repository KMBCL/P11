"""Tests de la lecture des fichiers JSON.

Clubs, compétitions et réservations, ainsi que les types des données JSON
du projet (quantités en nombres).
"""
import json
from pathlib import Path

from services.bookings import load_bookings
from services.clubs import load_clubs
from services.competitions import load_competitions

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
CLUBS_FILE = DATA_DIR / "clubs.json"


def test_load_clubs_returns_clubs_of_given_json_file(tmp_path: Path):
    """Les clubs chargés sont exactement ceux du fichier JSON fourni."""
    clubs = [
        {"name": "Club A", "email": "a@example.com", "points": 10},
        {"name": "Club B", "email": "b@example.com", "points": 5},
    ]
    clubs_file = tmp_path / "clubs.json"
    clubs_file.write_text(json.dumps({"clubs": clubs}), encoding="utf-8")

    assert load_clubs(str(clubs_file)) == clubs


def test_load_clubs_real_file_matches_its_json_content():
    """Les clubs chargés depuis ``clubs.json`` sont conformes au fichier."""
    with open(CLUBS_FILE, encoding="utf-8") as file:
        expected = json.load(file)["clubs"]

    loaded = load_clubs(str(CLUBS_FILE))

    assert loaded
    assert loaded == expected


def test_load_competitions_returns_competitions_of_given_json_file(
    tmp_path: Path,
):
    """Les compétitions chargées sont exactement celles du fichier fourni."""
    competitions = [
        {"name": "Compet 1", "date": "2030-01-01 10:00:00",
         "numberOfPlaces": 25},
        {"name": "Compet 2", "date": "2030-02-01 14:00:00",
         "numberOfPlaces": 10},
    ]
    competitions_file = tmp_path / "competitions.json"
    competitions_file.write_text(
        json.dumps({"competitions": competitions}), encoding="utf-8"
    )

    assert load_competitions(str(competitions_file)) == competitions


def test_load_bookings_returns_bookings_of_given_json_file(tmp_path: Path):
    """Les réservations chargées sont exactement celles du fichier fourni."""
    bookings = [
        {"club_name": "Club A", "competition_name": "Compet 1",
         "ordered_places": 3, "ordered_at": "2030-01-01 09:00:00"},
        {"club_name": "Club B", "competition_name": "Compet 2",
         "ordered_places": 5, "ordered_at": "2030-01-02 15:30:00"},
    ]
    bookings_file = tmp_path / "bookings.json"
    bookings_file.write_text(
        json.dumps({"bookings": bookings}), encoding="utf-8"
    )

    assert load_bookings(str(bookings_file)) == bookings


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
