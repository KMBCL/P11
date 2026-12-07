"""Tests du chargement des compétitions depuis le fichier JSON."""
import json
from pathlib import Path

from competitions import load_competitions


def test_load_competitions_returns_competitions_of_given_json_file(
    tmp_path: Path,
):
    """Les compétitions chargées sont exactement celles du fichier fourni."""
    competitions = [
        {"name": "Compet 1", "date": "2030-01-01 10:00:00",
         "numberOfPlaces": "25"},
        {"name": "Compet 2", "date": "2030-02-01 14:00:00",
         "numberOfPlaces": "10"},
    ]
    competitions_file = tmp_path / "competitions.json"
    competitions_file.write_text(
        json.dumps({"competitions": competitions}), encoding="utf-8"
    )

    assert load_competitions(str(competitions_file)) == competitions
