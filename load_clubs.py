"""Chargement des clubs depuis le fichier JSON."""
import json


def load_clubs(path="clubs.json"):
    """Retourne la liste des clubs lue dans le fichier JSON."""
    with open(path) as clubs_file:
        return json.load(clubs_file)["clubs"]
