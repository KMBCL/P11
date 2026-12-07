"""Tests de l'écriture des clubs dans un fichier JSON."""
import json
from pathlib import Path

import clubs


def test_save_clubs_writes_given_clubs_to_json_file(tmp_path: Path):
    """Les clubs fournis sont écrits dans le fichier JSON, sous ``clubs``."""
    club_list = [
        {"name": "Club A", "email": "a@example.com", "points": "10"},
        {"name": "Club B", "email": "b@example.com", "points": "5"},
    ]
    clubs_file = tmp_path / "clubs.json"

    clubs.save_clubs(club_list, str(clubs_file))

    written = json.loads(clubs_file.read_text(encoding="utf-8"))
    assert written == {"clubs": club_list}
