"""Lecture et écriture des compétitions dans le fichier JSON."""
import json
import os
from datetime import datetime

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def is_past(competition: dict) -> bool:
    """Indique si la compétition a déjà eu lieu.

    Jugé à l'heure locale de la machine qui héberge le serveur.
    """
    return datetime.strptime(competition["date"], DATE_FORMAT) < datetime.now()


def upcoming_competitions(competitions: list[dict]) -> list[dict]:
    """Retourne les compétitions qui n'ont pas encore eu lieu."""
    return [
        competition for competition in competitions
        if not is_past(competition)
    ]


def load_competitions(path="data/competitions.json"):
    """Retourne la liste des compétitions lue dans le fichier JSON."""
    with open(path) as competitions_file:
        return json.load(competitions_file)["competitions"]


def save_competitions(
    competitions: list[dict], path: str = "data/competitions.json"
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
