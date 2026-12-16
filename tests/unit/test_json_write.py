"""Tests de l'écriture des JSON : clubs, compétitions, réservations."""
import json
from pathlib import Path

from services import bookings, clubs, competitions


def test_save_clubs_writes_given_clubs_to_json_file(tmp_path: Path):
    """Les clubs fournis sont écrits dans le fichier JSON, sous ``clubs``."""
    club_list = [
        {"name": "Club A", "email": "a@example.com", "points": 10},
        {"name": "Club B", "email": "b@example.com", "points": 5},
    ]
    clubs_file = tmp_path / "clubs.json"

    clubs.save_clubs(club_list, str(clubs_file))

    written = json.loads(clubs_file.read_text(encoding="utf-8"))
    assert written == {"clubs": club_list}


def test_save_competitions_writes_given_competitions_to_json_file(
    tmp_path: Path,
):
    """Les compétitions fournies sont écrites dans le fichier JSON."""
    competition_list = [
        {
            "name": "Compet 1",
            "date": "2030-01-01 10:00:00",
            "numberOfPlaces": 25,
        },
        {
            "name": "Compet 2",
            "date": "2030-02-01 14:00:00",
            "numberOfPlaces": 10,
        },
    ]
    competitions_file = tmp_path / "competitions.json"

    competitions.save_competitions(competition_list, str(competitions_file))

    written = json.loads(competitions_file.read_text(encoding="utf-8"))
    assert written == {"competitions": competition_list}


def test_save_bookings_writes_given_bookings_to_json_file(tmp_path: Path):
    """Les réservations fournies sont écrites dans le fichier JSON."""
    booking_list = [
        {
            "club_name": "Club A",
            "competition_name": "Compet 1",
            "ordered_places": 3,
            "ordered_at": "2030-01-01 09:00:00",
        },
        {
            "club_name": "Club B",
            "competition_name": "Compet 2",
            "ordered_places": 5,
            "ordered_at": "2030-01-02 15:30:00",
        },
    ]
    bookings_file = tmp_path / "bookings.json"

    bookings.save_bookings(booking_list, str(bookings_file))

    written = json.loads(bookings_file.read_text(encoding="utf-8"))
    assert written == {"bookings": booking_list}
