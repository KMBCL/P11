"""Parcours fonctionnel de connexion : accueil, page welcome, déconnexion.

Le test pilote un vrai navigateur (Playwright) sur un vrai serveur
(fixture ``live_server``), sur des JSON isolés.
"""
import re

from playwright.sync_api import Page, expect

CLUBS = [{"name": "Club A", "email": "a@example.com", "points": 10}]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 25},
]


def test_secretary_logs_in_sees_welcome_page_and_logs_out(page: Page, live_server: str):
    """La secrétaire se connecte depuis l'accueil, arrive sur la page welcome
    de son club, puis se déconnecte et revient à l'accueil.
    """
    page.goto(f"{live_server}/")
    page.locator('input[name="email"]').fill("a@example.com")
    page.get_by_role("button", name="Enter").click()

    expect(page).to_have_url(re.compile(r"/welcome/Club%20A$"))
    expect(page.get_by_role("heading", name="Welcome, a@example.com")).to_be_visible()

    page.get_by_role("link", name="Logout").click()

    expect(page).to_have_url(f"{live_server}/")
    expect(page.get_by_role("heading", name="Welcome to the GUDLFT Registration Portal!")).to_be_visible()
