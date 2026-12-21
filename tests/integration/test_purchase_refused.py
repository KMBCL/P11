"""Tests des commandes refusées (POST /purchasePlaces) : redirection avec le
message du refus, et rien n'est écrit dans les JSON.

Données isolées : fixture ``server`` du ``conftest.py``, alimentée par
``CLUBS`` et ``COMPETITIONS`` de ``booking_helpers``.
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
)


@pytest.mark.parametrize(
    ("club", "competition", "places", "message"),
    [
        pytest.param(
            "Club A",
            "Compet 1",
            0,
            "Please order at least one place.",
            id="zero_places",
        ),
        pytest.param(
            "Club A",
            "Compet 1",
            -1,
            "Please order at least one place.",
            id="negative_places",
        ),
        pytest.param(
            "Club Rich",
            "Compet 1",
            13,
            "Limit of 12 places per order exceeded.",
            id="more_than_12_places_at_once",
        ),
        pytest.param(
            "Club A",
            "Unknown Compet",
            1,
            "Unknown competition.",
            id="unknown_competition",
        ),
        pytest.param(
            "Club A",
            "Compet 1",
            11,
            "Not enough points.",
            id="not_enough_points",
        ),
        pytest.param(
            "Club A",
            "Small Compet",
            3,
            "Not enough places.",
            id="not_enough_places",
        ),
    ],
)
def test_refused_order_redirects_to_club_welcome_with_message(
    server: ModuleType, club: str, competition: str, places: int, message: str
):
    """Commande refusée : redirection vers la page welcome du club (GET,
    code 200) avec le message du refus.

    Moins d'une place (0 ou négatif) : il faut au moins une place. Plus de
    12 places en une commande : le Club Rich a assez de points et la
    compétition assez de places, seule la limite par commande s'applique.
    Compétition inconnue. Points insuffisants : 11 places pour les 10
    points du Club A. Places insuffisantes : 3 places pour les 2 de
    ``Small Compet``.
    """
    response = purchase(
        server, club, places, follow_redirects=True, competition=competition
    )

    assert response.request.path == f"/welcome/{club}"
    assert response.status_code == 200
    assert message in response.get_data(as_text=True)


def test_purchase_for_unknown_club_redirects_to_index_with_message(
    server: ModuleType,
):
    """Club inconnu : pas de page welcome possible, redirection vers
    l'accueil (GET, code 200) avec le message du refus.
    """
    response = purchase(server, "Unknown Club", 1, follow_redirects=True)

    assert response.request.path == "/"
    assert response.status_code == 200
    assert "Unknown club." in response.get_data(as_text=True)


def test_purchase_beyond_12_cumulated_places_redirects_with_total_limit(
    server: ModuleType,
):
    """12 places déjà commandées, puis 1 de plus : refus, redirection vers
    la page welcome du club (GET, code 200) avec le message du total.

    Le message rappelle les places déjà commandées.
    """
    purchase(server, "Club Rich", 12)
    response = purchase(server, "Club Rich", 1, follow_redirects=True)

    assert response.request.path == "/welcome/Club Rich"
    assert response.status_code == 200
    assert (
        "Limit of 12 places ordered in total exceeded. "
        "Already ordered: 12."
    ) in response.get_data(as_text=True)


def test_purchase_for_past_competition_shows_welcome_page_with_message(
    server: ModuleType,
):
    """Réserver une compétition passée : refus, retour à la page welcome
    (liste des compétitions) avec le message du refus.

    « Passée » se juge à l'heure de la machine qui héberge le serveur :
    ``Old Compet`` (2020) l'est, quelle que soit la date d'exécution.
    """
    response = purchase(
        server, "Club A", 1, follow_redirects=True, competition="Old Compet"
    )

    page = response.get_data(as_text=True)
    assert "Welcome, a@example.com" in page
    assert "This competition is over." in page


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
    purchase(server, club, places)

    assert server.competitions[0]["numberOfPlaces"] == 25
    assert places_in_json(tmp_path) == 25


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
        purchase(server, club, previous_places)
    purchase(server, club, places)

    assert points_in_json(tmp_path, club) == expected_points
    assert places_in_json(tmp_path) == expected_places
    assert len(bookings_in_json(tmp_path)) == expected_bookings


def test_purchase_for_past_competition_writes_nothing(
    server: ModuleType, tmp_path: Path
):
    """Réserver une compétition passée : refus, points du club, places
    de la compétition et réservations inchangés dans les JSON.
    """
    purchase(server, "Club A", 1, competition="Old Compet")

    assert points_in_json(tmp_path, "Club A") == 10
    assert places_in_json(tmp_path, "Old Compet") == 25
    assert len(bookings_in_json(tmp_path)) == 0
