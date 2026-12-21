"""Tests des commandes acceptées (POST /purchasePlaces) : points, places et
réservation écrits en JSON, redirection vers la page welcome du club.

Règle : une réservation = une place = un point. Données isolées : fixture
``server`` du ``conftest.py``, alimentée par ``CLUBS`` et ``COMPETITIONS``
de ``booking_helpers``.
"""

from pathlib import Path
from types import ModuleType

import pytest

# CLUBS et COMPETITIONS : lus par la fixture ``server`` via ``request.module``.
from .booking_helpers import (  # noqa: F401
    CLUBS,
    COMPETITIONS,
    bookings_in_json,
    places_in_json,
    points_in_json,
    purchase,
    read_json,
)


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
    purchase(server, "Club A", places)

    assert points_in_json(tmp_path, checked_club) == expected_points


def test_purchase_deducts_places_from_competition_in_json(
    server: ModuleType, tmp_path: Path
):
    """Réserver 3 places retire 3 places à la compétition dans le JSON."""
    purchase(server, "Club A", 3)

    assert places_in_json(tmp_path) == 22


def test_purchase_writes_booking_in_bookings_json(
    server: ModuleType, tmp_path: Path
):
    """Une réservation est enregistrée dans ``bookings.json``.

    Table de liaison club / compétition : nom du club, nom de la
    compétition, places commandées et date de la commande.
    """
    purchase(server, "Club A", 3)

    booking = read_json(tmp_path / "data" / "bookings.json", "bookings")[0]
    assert booking["club_name"] == "Club A"
    assert booking["competition_name"] == "Compet 1"
    assert booking["ordered_places"] == 3
    assert "ordered_at" in booking


def test_purchase_12_places_at_once_is_accepted(
    server: ModuleType, tmp_path: Path
):
    """12 places en une commande : la limite est atteinte, pas dépassée."""
    purchase(server, "Club Rich", 12)

    assert bookings_in_json(tmp_path)[0]["ordered_places"] == 12


@pytest.mark.parametrize("places", range(1, 13))
def test_accepted_order_redirects_to_club_welcome_with_success_message(
    server: ModuleType, places: int
):
    """Commande acceptée (1 à 12 places) : redirection vers la page welcome
    du club (GET, code 200), le message de succès affiche le nombre de
    places achetées.

    Le Club Rich (30 points) couvre toutes les commandes jusqu'à 12 places.
    """
    response = purchase(server, "Club Rich", places, follow_redirects=True)

    assert response.request.path == "/welcome/Club Rich"
    assert response.status_code == 200
    assert (
        f"Great-booking complete! You booked {places} place(s)."
    ) in response.get_data(as_text=True)
