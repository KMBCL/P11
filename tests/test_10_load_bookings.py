"""Tests du chargement des réservations depuis le fichier JSON."""
import json
from pathlib import Path

from bookings import load_bookings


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
