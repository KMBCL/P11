"""Données et fonctions communes aux tests de réservation.

- ``CLUBS`` et ``COMPETITIONS`` : jeu de données commun, à importer dans
  chaque module de test ; la fixture ``server`` du ``conftest.py`` le lit
  via ``request.module``.
- Fonctions de relecture des JSON temporaires (``tmp_path / "data"``) et
  de soumission d'une commande.
"""

import json
from pathlib import Path
from types import ModuleType

CLUBS = [
    {"name": "Club A", "email": "a@example.com", "points": 10},
    {"name": "Club B", "email": "b@example.com", "points": 5},
    {"name": "Club Zero", "email": "z@example.com", "points": 0},
    {"name": "Club Rich", "email": "r@example.com", "points": 30},
]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 25},
    {
        "name": "Small Compet",
        "date": "2030-01-01 10:00:00",
        "numberOfPlaces": 2,
    },
    {
        "name": "Old Compet",
        "date": "2020-03-27 10:00:00",
        "numberOfPlaces": 25,
    },
]


def read_json(path: Path, key: str):
    """Relit le fichier JSON ``path`` et retourne la liste sous ``key``."""
    return json.loads(path.read_text(encoding="utf-8"))[key]


def points_in_json(tmp_path: Path, club_name: str):
    """Retourne les points du club lus dans ``clubs.json``."""
    clubs = read_json(tmp_path / "data" / "clubs.json", "clubs")
    club = next(club for club in clubs if club["name"] == club_name)
    return club["points"]


def places_in_json(tmp_path: Path, competition_name="Compet 1"):
    """Retourne les places de la compétition lues dans le JSON.

    La compétition est ``Compet 1`` par défaut.
    """
    competitions = read_json(
        tmp_path / "data" / "competitions.json", "competitions"
    )
    competition = next(
        competition
        for competition in competitions
        if competition["name"] == competition_name
    )
    return competition["numberOfPlaces"]


def bookings_in_json(tmp_path: Path):
    """Retourne les réservations lues dans ``bookings.json``."""
    return read_json(tmp_path / "data" / "bookings.json", "bookings")


def purchase(
    server: ModuleType,
    club: str,
    places: int,
    follow_redirects=False,
    competition="Compet 1",
):
    """Soumet une réservation de ``places`` places pour ``club``.

    La compétition est ``Compet 1`` par défaut.
    """
    return server.app.test_client().post(
        "/purchasePlaces",
        data={"club": club, "competition": competition, "places": places},
        follow_redirects=follow_redirects,
    )
