"""Tests de l'écriture des réservations dans un fichier JSON."""
import json
from pathlib import Path

import bookings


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
