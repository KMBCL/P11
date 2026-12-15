"""Tests de la réservation (/purchasePlaces) : points et places en JSON.

Règle : une réservation = une place = un point. Les données sont isolées :
chaque test travaille sur des copies temporaires des fichiers JSON.
"""

import importlib
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

CLUBS = [
    {"name": "Club A", "email": "a@example.com", "points": "10"},
    {"name": "Club B", "email": "b@example.com", "points": "5"},
    {"name": "Club Zero", "email": "z@example.com", "points": "0"},
    {"name": "Club Rich", "email": "r@example.com", "points": "30"},
]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": "25"}
]


def _write_json(path: Path, key: str, content: list[dict]):
    """Écrit ``content`` dans le fichier JSON ``path`` sous la clé ``key``."""
    path.write_text(json.dumps({key: content}), encoding="utf-8")


def _read_json(path: Path, key: str):
    """Relit le fichier JSON ``path`` et retourne la liste sous ``key``."""
    return json.loads(path.read_text(encoding="utf-8"))[key]


def _points_in_json(tmp_path: Path, club_name: str):
    """Retourne les points du club lus dans ``clubs.json``."""
    clubs = _read_json(tmp_path / "clubs.json", "clubs")
    club = next(club for club in clubs if club["name"] == club_name)
    return int(club["points"])


def _places_in_json(tmp_path: Path):
    """Retourne les places de ``Compet 1`` lues dans le JSON."""
    competitions = _read_json(tmp_path / "competitions.json", "competitions")
    return int(competitions[0]["numberOfPlaces"])


def _bookings_in_json(tmp_path: Path):
    """Retourne les réservations lues dans ``bookings.json``."""
    return _read_json(tmp_path / "bookings.json", "bookings")


def _purchase(
    server: ModuleType, club: str, places: int, follow_redirects=False
):
    """Soumet une réservation de ``places`` places pour ``club``."""
    return server.app.test_client().post(
        "/purchasePlaces",
        data={"club": club, "competition": "Compet 1", "places": places},
        follow_redirects=follow_redirects,
    )


@pytest.fixture
def server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Fournir ``server`` importé à neuf, sur des JSON temporaires isolés."""
    _write_json(tmp_path / "clubs.json", "clubs", CLUBS)
    _write_json(tmp_path / "competitions.json", "competitions", COMPETITIONS)
    _write_json(tmp_path / "bookings.json", "bookings", [])
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("server", None)
    module = importlib.import_module("server")
    yield module
    sys.modules.pop("server", None)


def test_purchase_deducts_points_from_club_in_json(
    server: ModuleType, tmp_path: Path
):
    """Réserver 3 places retire 3 points au club dans ``clubs.json``."""
    _purchase(server, "Club A", 3)

    assert _points_in_json(tmp_path, "Club A") == 7


def test_purchase_leaves_other_clubs_points_unchanged_in_json(
    server: ModuleType, tmp_path: Path
):
    """Les points des autres clubs ne bougent pas dans ``clubs.json``."""
    _purchase(server, "Club A", 3)

    assert _points_in_json(tmp_path, "Club B") == 5


def test_purchase_deducts_places_from_competition_in_json(
    server: ModuleType, tmp_path: Path
):
    """Réserver 3 places retire 3 places à la compétition dans le JSON."""
    _purchase(server, "Club A", 3)

    assert _places_in_json(tmp_path) == 22


def test_purchase_more_places_than_points_keeps_club_points_in_json(
    server: ModuleType, tmp_path: Path
):
    """Une demande de 11 places avec 10 points est refusée : points intacts."""
    _purchase(server, "Club A", 11)

    assert _points_in_json(tmp_path, "Club A") == 10


def test_purchase_more_places_than_points_keeps_competition_places(
    server: ModuleType, tmp_path: Path
):
    """Une demande de 11 places avec 10 points est refusée : places intactes.

    Vérifié en mémoire et dans ``competitions.json``.
    """
    _purchase(server, "Club A", 11)

    assert int(server.competitions[0]["numberOfPlaces"]) == 25
    assert _places_in_json(tmp_path) == 25


def test_purchase_with_zero_points_keeps_competition_places(
    server: ModuleType, tmp_path: Path
):
    """Un club sans point ne peut rien réserver : places intactes.

    Vérifié en mémoire et dans ``competitions.json``.
    """
    _purchase(server, "Club Zero", 1)

    assert int(server.competitions[0]["numberOfPlaces"]) == 25
    assert _places_in_json(tmp_path) == 25


def test_purchase_writes_booking_in_bookings_json(
    server: ModuleType, tmp_path: Path
):
    """Une réservation est enregistrée dans ``bookings.json``.

    Table de liaison club / compétition : nom du club, nom de la
    compétition, places commandées et date de la commande.
    """
    _purchase(server, "Club A", 3)

    booking = _read_json(tmp_path / "bookings.json", "bookings")[0]
    assert booking["club_name"] == "Club A"
    assert booking["competition_name"] == "Compet 1"
    assert booking["ordered_places"] == 3
    assert "ordered_at" in booking


def test_purchase_more_than_12_places_at_once_redirects_with_order_limit(
    server: ModuleType,
):
    """Plus de 12 places en une commande : refus, message de limite.

    Le club a assez de points et la compétition assez de places : seule la
    limite par commande s'applique.
    """
    response = _purchase(server, "Club Rich", 13, follow_redirects=True)

    assert response.request.path == "/"
    assert "Limit of 12 places per order exceeded." in response.get_data(
        as_text=True
    )


def test_purchase_beyond_12_cumulated_places_redirects_with_total_limit(
    server: ModuleType,
):
    """12 places déjà commandées, puis 1 de plus : refus, message du total.

    Le message rappelle les places déjà commandées.
    """
    _purchase(server, "Club Rich", 12)
    response = _purchase(server, "Club Rich", 1, follow_redirects=True)

    assert response.request.path == "/"
    assert (
        "Limit of 12 places ordered in total exceeded. "
        "Already ordered: 12."
    ) in response.get_data(as_text=True)


def test_purchase_zero_places_redirects_with_minimum_order_error(
    server: ModuleType,
):
    """Une commande de 0 place est refusée : il faut au moins une place."""
    response = _purchase(server, "Club A", 0, follow_redirects=True)

    assert response.request.path == "/"
    assert "Please order at least one place." in response.get_data(
        as_text=True
    )


def test_purchase_negative_places_redirects_with_minimum_order_error(
    server: ModuleType,
):
    """Une commande négative est refusée : il faut au moins une place."""
    response = _purchase(server, "Club A", -1, follow_redirects=True)

    assert response.request.path == "/"
    assert "Please order at least one place." in response.get_data(
        as_text=True
    )


def test_purchase_negative_places_writes_nothing(
    server: ModuleType, tmp_path: Path
):
    """Commande négative refusée : points, places et réservations intacts."""
    _purchase(server, "Club A", -1)

    assert _points_in_json(tmp_path, "Club A") == 10
    assert _places_in_json(tmp_path) == 25
    assert _bookings_in_json(tmp_path) == []


def test_purchase_over_order_limit_writes_nothing(
    server: ModuleType, tmp_path: Path
):
    """Plus de 12 places refusées : points, places et réservations intacts."""
    _purchase(server, "Club Rich", 13)

    assert _points_in_json(tmp_path, "Club Rich") == 30
    assert _places_in_json(tmp_path) == 25
    assert _bookings_in_json(tmp_path) == []


def test_purchase_over_total_limit_writes_nothing(
    server: ModuleType, tmp_path: Path
):
    """12 places commandées puis 1 refusée : seule la 1re commande compte.

    Les JSON restent à l'état laissé par la commande de 12 places.
    """
    _purchase(server, "Club Rich", 12)
    _purchase(server, "Club Rich", 1)

    assert _points_in_json(tmp_path, "Club Rich") == 18
    assert _places_in_json(tmp_path) == 13
    assert len(_bookings_in_json(tmp_path)) == 1


def test_purchase_12_places_at_once_is_accepted(
    server: ModuleType, tmp_path: Path
):
    """12 places en une commande : la limite est atteinte, pas dépassée."""
    _purchase(server, "Club Rich", 12)

    assert _bookings_in_json(tmp_path)[0]["ordered_places"] == 12
