"""Tests de la réservation (/book puis /purchasePlaces) : points et places
en JSON, redirection vers la page welcome du club.

Règle : une réservation = une place = un point. Les données sont isolées :
chaque test travaille sur des copies temporaires des fichiers JSON
(fixture ``server`` du ``conftest.py``, alimentée par ``CLUBS`` et
``COMPETITIONS``).
"""

import json
from pathlib import Path
from types import ModuleType

import pytest

from services.purchase_places import MAX_CLUB_COMPETITION_PLACES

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


def _read_json(path: Path, key: str):
    """Relit le fichier JSON ``path`` et retourne la liste sous ``key``."""
    return json.loads(path.read_text(encoding="utf-8"))[key]


def _points_in_json(tmp_path: Path, club_name: str):
    """Retourne les points du club lus dans ``clubs.json``."""
    clubs = _read_json(tmp_path / "data" / "clubs.json", "clubs")
    club = next(club for club in clubs if club["name"] == club_name)
    return club["points"]


def _places_in_json(tmp_path: Path, competition_name="Compet 1"):
    """Retourne les places de la compétition lues dans le JSON.

    La compétition est ``Compet 1`` par défaut.
    """
    competitions = _read_json(
        tmp_path / "data" / "competitions.json", "competitions"
    )
    competition = next(
        competition
        for competition in competitions
        if competition["name"] == competition_name
    )
    return competition["numberOfPlaces"]


def _bookings_in_json(tmp_path: Path):
    """Retourne les réservations lues dans ``bookings.json``."""
    return _read_json(tmp_path / "data" / "bookings.json", "bookings")


def _purchase(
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

    booking = _read_json(tmp_path / "data" / "bookings.json", "bookings")[0]
    assert booking["club_name"] == "Club A"
    assert booking["competition_name"] == "Compet 1"
    assert booking["ordered_places"] == 3
    assert "ordered_at" in booking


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
    response = _purchase(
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
    response = _purchase(server, "Unknown Club", 1, follow_redirects=True)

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
    _purchase(server, "Club Rich", 12)
    response = _purchase(server, "Club Rich", 1, follow_redirects=True)

    assert response.request.path == "/welcome/Club Rich"
    assert response.status_code == 200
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
def test_accepted_order_redirects_to_club_welcome_with_success_message(
    server: ModuleType, places: int
):
    """Commande acceptée (1 à 12 places) : redirection vers la page welcome
    du club (GET, code 200), le message de succès affiche le nombre de
    places achetées.

    Le Club Rich (30 points) couvre toutes les commandes jusqu'à 12 places.
    """
    response = _purchase(server, "Club Rich", places, follow_redirects=True)

    assert response.request.path == "/welcome/Club Rich"
    assert response.status_code == 200
    assert (
        f"Great-booking complete! You booked {places} place(s)."
    ) in response.get_data(as_text=True)


def test_booking_form_is_reached_with_get(server: ModuleType):
    """Le formulaire de réservation s'ouvre en GET (code 200), à l'adresse
    ``/book/<compétition>/<club>``, avec ses champs club, compétition et
    places.
    """
    response = server.app.test_client().get("/book/Compet 1/Club A")

    page = response.get_data(as_text=True)
    assert response.request.path == "/book/Compet 1/Club A"
    assert response.status_code == 200
    assert 'name="club"' in page
    assert 'name="competition"' in page
    assert 'name="places"' in page


def test_booking_form_limits_places_to_max_per_order(server: ModuleType):
    """Le champ places du formulaire de réservation est borné par la règle
    de réservation : ``max`` vaut ``MAX_CLUB_COMPETITION_PLACES`` (12).
    """
    response = server.app.test_client().get("/book/Compet 1/Club A")

    page = response.get_data(as_text=True)
    assert f'max="{MAX_CLUB_COMPETITION_PLACES}"' in page


def test_booking_form_for_unknown_club_redirects_to_index_with_message(
    server: ModuleType,
):
    """Formulaire de réservation pour un club inconnu : redirection vers
    l'accueil (GET, code 200) avec le message « Unknown club. ».
    """
    response = server.app.test_client().get(
        "/book/Compet 1/Unknown Club", follow_redirects=True
    )

    assert response.request.path == "/"
    assert response.status_code == 200
    assert "Unknown club." in response.get_data(as_text=True)


def test_booking_form_for_unknown_competition_redirects_to_welcome_with_message(
    server: ModuleType,
):
    """Formulaire de réservation pour une compétition inconnue : redirection
    vers la page welcome du club (GET, code 200) avec le message
    « Unknown competition. ».
    """
    response = server.app.test_client().get(
        "/book/Unknown Compet/Club A", follow_redirects=True
    )

    assert response.request.path == "/welcome/Club A"
    assert response.status_code == 200
    assert "Unknown competition." in response.get_data(as_text=True)


def test_booking_form_for_past_competition_redirects_to_welcome_with_message(
    server: ModuleType,
):
    """Formulaire de réservation pour une compétition passée (URL tapée à la
    main) : redirection vers la page welcome du club (GET, code 200) avec le
    message « This competition is over. ».
    """
    response = server.app.test_client().get(
        "/book/Old Compet/Club A", follow_redirects=True
    )

    assert response.request.path == "/welcome/Club A"
    assert response.status_code == 200
    assert "This competition is over." in response.get_data(as_text=True)


def test_purchase_for_past_competition_shows_welcome_page_with_message(
    server: ModuleType,
):
    """Réserver une compétition passée : refus, retour à la page welcome
    (liste des compétitions) avec le message du refus.

    « Passée » se juge à l'heure de la machine qui héberge le serveur :
    ``Old Compet`` (2020) l'est, quelle que soit la date d'exécution.
    """
    response = _purchase(
        server, "Club A", 1, follow_redirects=True, competition="Old Compet"
    )

    page = response.get_data(as_text=True)
    assert "Welcome, a@example.com" in page
    assert "This competition is over." in page


def test_purchase_for_past_competition_writes_nothing(
    server: ModuleType, tmp_path: Path
):
    """Réserver une compétition passée : refus, points du club, places
    de la compétition et réservations inchangés dans les JSON.
    """
    _purchase(server, "Club A", 1, competition="Old Compet")

    assert _points_in_json(tmp_path, "Club A") == 10
    assert _places_in_json(tmp_path, "Old Compet") == 25
    assert len(_bookings_in_json(tmp_path)) == 0
