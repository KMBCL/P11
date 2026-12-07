"""Lecture et écriture des compétitions dans le fichier JSON."""
import json
import os


def load_competitions(path="competitions.json"):
    """Retourne la liste des compétitions lue dans le fichier JSON."""
    with open(path) as competitions_file:
        return json.load(competitions_file)["competitions"]


def save_competitions(
    competitions: list[dict], path: str = "competitions.json"
):
    """Écrit la liste des compétitions dans le fichier JSON.

    Les compétitions sont écrites sous la clé ``competitions``.
    L'écriture passe par un fichier temporaire remplacé d'un seul coup :
    le fichier d'origine n'est jamais laissé à moitié écrit.
    """
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as temp_file:
        json.dump({"competitions": competitions}, temp_file, indent=4)
    os.replace(temp_path, path)
