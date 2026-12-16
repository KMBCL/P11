"""Lecture et écriture des réservations dans le fichier JSON."""
import json
import os


def load_bookings(path="data/bookings.json"):
    """Retourne la liste des réservations lue dans le fichier JSON."""
    with open(path) as bookings_file:
        return json.load(bookings_file)["bookings"]


def save_bookings(bookings: list[dict], path: str = "data/bookings.json"):
    """Écrit la liste des réservations dans le fichier JSON.

    Les réservations sont écrites sous la clé ``bookings``.
    L'écriture passe par un fichier temporaire remplacé d'un seul coup :
    le fichier d'origine n'est jamais laissé à moitié écrit.
    """
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as temp_file:
        json.dump({"bookings": bookings}, temp_file, indent=4)
    os.replace(temp_path, path)
