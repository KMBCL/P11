"""Tests de l'écriture des compétitions dans un fichier JSON."""
import json
from pathlib import Path

import competitions


def test_save_competitions_writes_given_competitions_to_json_file(
    tmp_path: Path,
):
    """Les compétitions fournies sont écrites dans le fichier JSON."""
    competition_list = [
        {
            "name": "Compet 1",
            "date": "2030-01-01 10:00:00",
            "numberOfPlaces": "25",
        },
        {
            "name": "Compet 2",
            "date": "2030-02-01 14:00:00",
            "numberOfPlaces": "10",
        },
    ]
    competitions_file = tmp_path / "competitions.json"

    competitions.save_competitions(competition_list, str(competitions_file))

    written = json.loads(competitions_file.read_text(encoding="utf-8"))
    assert written == {"competitions": competition_list}
