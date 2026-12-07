"""Tests du chargement des clubs depuis le fichier JSON."""
import json
from pathlib import Path

from load_clubs import load_clubs

CLUBS_FILE = Path(__file__).resolve().parent.parent / "clubs.json"


def test_load_clubs_returns_clubs_of_given_json_file(tmp_path: Path):
    """Les clubs chargés sont exactement ceux du fichier JSON fourni."""
    clubs = [
        {"name": "Club A", "email": "a@example.com", "points": "10"},
        {"name": "Club B", "email": "b@example.com", "points": "5"},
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
