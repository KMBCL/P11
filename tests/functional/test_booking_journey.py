"""Parcours fonctionnels de réservation : connexion, formulaire, achat.

Les tests pilotent un vrai navigateur (Playwright) sur un vrai serveur
(fixture ``live_server``), sur des JSON isolés. Le Club B a déjà réservé
9 places sur ``Compet 1`` (``BOOKINGS``) et n'a plus que 4 points.
"""
import re

from playwright.sync_api import Page, expect

CLUBS = [
    {"name": "Club A", "email": "a@example.com", "points": 10},
    {"name": "Club B", "email": "b@example.com", "points": 4},
]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 25},
]
BOOKINGS = [
    {
        "club_name": "Club B",
        "competition_name": "Compet 1",
        "ordered_places": 9,
        "ordered_at": "2026-12-01 10:00:00",
    },
]


def _log_in_and_book(page: Page, live_server: str, email: str, places: int):
    """Se connecte avec ``email``, ouvre le formulaire de ``Compet 1`` et commande ``places`` places."""
    page.goto(f"{live_server}/")
    page.locator('input[name="email"]').fill(email)
    page.get_by_role("button", name="Enter").click()
    page.get_by_role("link", name="Book Places").click()
    page.locator('input[name="places"]').fill(str(places))
    page.get_by_role("button", name="Book").click()


def test_secretary_books_places_and_sees_points_and_places_updated(page: Page, live_server: str):
    """Le Club A (10 points) réserve 3 places sur ``Compet 1`` (25 places) :
    retour à la page welcome avec le message de succès, 7 points et
    22 places affichés.
    """
    _log_in_and_book(page, live_server, "a@example.com", 3)

    body = page.locator("body")
    expect(page).to_have_url(re.compile(r"/welcome/Club%20A$"))
    expect(body).to_contain_text("Great-booking complete! You booked 3 place(s).")
    expect(body).to_contain_text("Points available: 7")
    expect(body).to_contain_text("Number of Places: 22")


def test_secretary_order_beyond_total_limit_is_refused_with_message(page: Page, live_server: str):
    """Le Club B commande 4 places : ses 4 points suffisent, mais avec les
    9 places déjà réservées le total dépasse 12. Refus, retour à la page
    welcome avec le message du total.
    """
    _log_in_and_book(page, live_server, "b@example.com", 4)

    expect(page).to_have_url(re.compile(r"/welcome/Club%20B$"))
    expect(page.locator("body")).to_contain_text(
        "Limit of 12 places ordered in total exceeded. Already ordered: 9."
    )
