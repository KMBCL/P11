"""Lecture et écriture des clubs dans le fichier JSON."""
import json
import os


def load_clubs(path="data/clubs.json"):
    """Retourne la liste des clubs lue dans le fichier JSON."""
    with open(path) as clubs_file:
        return json.load(clubs_file)["clubs"]


def save_clubs(clubs: list[dict], path: str = "data/clubs.json"):
    """Écrit la liste des clubs dans le fichier JSON, sous la clé ``clubs``.

    L'écriture passe par un fichier temporaire remplacé d'un seul coup :
    le fichier d'origine n'est jamais laissé à moitié écrit.
    """
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as temp_file:
        json.dump({"clubs": clubs}, temp_file, indent=4)
    os.replace(temp_path, path)
