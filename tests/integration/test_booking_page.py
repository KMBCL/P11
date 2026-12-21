"""Tests du formulaire de réservation (GET /book/<compétition>/<club>).

Données isolées : fixture ``server`` du ``conftest.py``, alimentée par
``CLUBS`` et ``COMPETITIONS`` de ``booking_helpers``.
"""

from types import ModuleType

from services.purchase_places import MAX_CLUB_COMPETITION_PLACES

# Lus par la fixture ``server`` via ``request.module``.
from .booking_helpers import CLUBS, COMPETITIONS  # noqa: F401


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
