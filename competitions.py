"""Lecture des compétitions dans le fichier JSON."""
import json


def load_competitions(path="competitions.json"):
    """Retourne la liste des compétitions lue dans le fichier JSON."""
    with open(path) as competitions_file:
        return json.load(competitions_file)["competitions"]
