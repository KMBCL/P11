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
    {"name": "Club A", "email": "a@example.com", "points": 10},
    {"name": "Club B", "email": "b@example.com", "points": 5},
    {"name": "Club Zero", "email": "z@example.com", "points": 0},
    {"name": "Club Rich", "email": "r@example.com", "points": 30},
]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 25}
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
    return club["points"]


def _places_in_json(tmp_path: Path):
    """Retourne les places de ``Compet 1`` lues dans le JSON."""
    competitions = _read_json(tmp_path / "competitions.json", "competitions")
    return competitions[0]["numberOfPlaces"]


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


@pytest.mark.parametrize(
    ("places", "checked_club", "expected_points"),
    [
        pytest.param(3, "Club A", 7, id="deducts_points_from_club"),
        pytest.param(3, "Club B", 5, id="other_clubs_unchanged"),
        pytest.param(11, "Club A", 10, id="more_places_than_points_refused"),
    ],
)
def test_purchase_by_club_a_sets_club_points_in_json(
    server: ModuleType,
    tmp_path: Path,
    places: int,
    checked_club: str,
    expected_points: int,
):
    """Points dans ``clubs.json`` après une commande du Club A (10 points).

    3 places retirent 3 points au club, sans toucher aux autres clubs ;
    11 places dépassent ses points : refus, points intacts.
    """
    _purchase(server, "Club A", places)

    assert _points_in_json(tmp_path, checked_club) == expected_points


def test_purchase_deducts_places_from_competition_in_json(
    server: ModuleType, tmp_path: Path
):
    """Réserver 3 places retire 3 places à la compétition dans le JSON."""
    _purchase(server, "Club A", 3)

    assert _places_in_json(tmp_path) == 22


@pytest.mark.parametrize(
    ("club", "places"),
    [
        pytest.param("Club A", 11, id="more_places_than_points"),
        pytest.param("Club Zero", 1, id="zero_points"),
    ],
)
def test_purchase_without_enough_points_keeps_competition_places(
    server: ModuleType, tmp_path: Path, club: str, places: int
):
    """Plus de places que de points (11 pour 10, ou 1 pour 0) : refus.

    Places intactes, vérifiées en mémoire et dans ``competitions.json``.
    """
    _purchase(server, club, places)

    assert server.competitions[0]["numberOfPlaces"] == 25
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


@pytest.mark.parametrize(
    ("club", "places", "message"),
    [
        pytest.param(
            "Club A", 0, "Please order at least one place.", id="zero_places"
        ),
        pytest.param(
            "Club A",
            -1,
            "Please order at least one place.",
            id="negative_places",
        ),
        pytest.param(
            "Club Rich",
            13,
            "Limit of 12 places per order exceeded.",
            id="more_than_12_places_at_once",
        ),
    ],
)
def test_refused_order_redirects_to_index_with_message(
    server: ModuleType, club: str, places: int, message: str
):
    """Commande refusée : retour à l'accueil avec le message du refus.

    Moins d'une place (0 ou négatif) : il faut au moins une place. Plus de
    12 places en une commande : le Club Rich a assez de points et la
    compétition assez de places, seule la limite par commande s'applique.
    """
    response = _purchase(server, club, places, follow_redirects=True)

    assert response.request.path == "/"
    assert message in response.get_data(as_text=True)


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


@pytest.mark.parametrize(
    (
        "club",
        "previous_orders",
        "places",
        "expected_points",
        "expected_places",
        "expected_bookings",
    ),
    [
        pytest.param("Club A", (), -1, 10, 25, 0, id="negative_places"),
        pytest.param("Club Rich", (), 13, 30, 25, 0, id="over_order_limit"),
        pytest.param("Club Rich", (12,), 1, 18, 13, 1, id="over_total_limit"),
    ],
)
def test_refused_order_writes_nothing(
    server: ModuleType,
    tmp_path: Path,
    club: str,
    previous_orders: tuple[int, ...],
    places: int,
    expected_points: int,
    expected_places: int,
    expected_bookings: int,
):
    """Commande refusée : points, places et réservations inchangés.

    Les JSON restent dans l'état laissé par les commandes acceptées avant
    (``previous_orders``) : initial sans commande préalable, sinon après la
    commande de 12 places pour la limite du total.
    """
    for previous_places in previous_orders:
        _purchase(server, club, previous_places)
    _purchase(server, club, places)

    assert _points_in_json(tmp_path, club) == expected_points
    assert _places_in_json(tmp_path) == expected_places
    assert len(_bookings_in_json(tmp_path)) == expected_bookings


def test_purchase_12_places_at_once_is_accepted(
    server: ModuleType, tmp_path: Path
):
    """12 places en une commande : la limite est atteinte, pas dépassée."""
    _purchase(server, "Club Rich", 12)

    assert _bookings_in_json(tmp_path)[0]["ordered_places"] == 12


@pytest.mark.parametrize("places", range(1, 13))
def test_accepted_order_shows_success_message_with_places(
    server: ModuleType, places: int
):
    """Commande acceptée (1 à 12 places) : le message de succès affiche le
    nombre de places achetées.

    Le Club Rich (30 points) couvre toutes les commandes jusqu'à 12 places.
    """
    response = _purchase(server, "Club Rich", places)

    assert (
        f"Great-booking complete! You booked {places} place(s)."
    ) in response.get_data(as_text=True)
