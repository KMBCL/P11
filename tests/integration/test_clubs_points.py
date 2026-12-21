"""Tests de la page publique des points des clubs (route ``/clubsPoints``).

Les tests passent par le vrai ``server``, sur des copies temporaires des
fichiers JSON (fixture ``server`` du ``conftest.py``). La page est lue sans
connexion préalable : aucune session n'est ouverte par les tests.

Les données affichées sont lues dans le contexte transmis au gabarit
(signal Flask ``template_rendered``), pas dans le HTML : changer la mise en
forme du tableau ne casse pas ces tests.
"""

from types import ModuleType

from flask import template_rendered

CLUB_A_NAME = "Club A"
CLUB_A_POINTS = 10

CLUB_B_NAME = "Club B"
CLUB_B_POINTS = 4

CLUB_C_NAME = "Club C"
CLUB_C_POINTS = 0

CLUBS = [
    {"name": CLUB_A_NAME, "email": "a@example.com", "points": CLUB_A_POINTS},
    {"name": CLUB_B_NAME, "email": "b@example.org", "points": CLUB_B_POINTS},
    {"name": CLUB_C_NAME, "email": "c@example.net", "points": CLUB_C_POINTS},
]
COMPETITIONS = [
    {"name": "Compet 1", "date": "2030-01-01 10:00:00", "numberOfPlaces": 5},
]


def _get_clubs_points_page(server: ModuleType):
    """Ouvre ``/clubsPoints`` sans être connecté.

    Retourne la réponse et le contexte transmis au gabarit.
    """
    contexts = []

    def record_context(_sender, context, **_extra):
        """Mémorise le contexte de chaque gabarit rendu."""
        contexts.append(context)

    with template_rendered.connected_to(record_context, server.app):
        response = server.app.test_client().get("/clubsPoints")

    assert contexts, "aucun gabarit n'a été rendu"
    return response, contexts[0]


def test_clubs_points_page_loads_without_login(server: ModuleType):
    """La page répond 200 à un visiteur non connecté, sans redirection."""
    response, _ = _get_clubs_points_page(server)

    assert response.status_code == 200
    assert response.request.path == "/clubsPoints"


def test_clubs_points_page_shows_each_club_with_its_points(server: ModuleType):
    """Chaque club est transmis au gabarit avec son nombre de points."""
    _, context = _get_clubs_points_page(server)

    points_by_name = {club["name"]: club["points"] for club in context["clubs"]}
    assert points_by_name[CLUB_A_NAME] == CLUB_A_POINTS
    assert points_by_name[CLUB_B_NAME] == CLUB_B_POINTS
    assert points_by_name[CLUB_C_NAME] == CLUB_C_POINTS


def test_clubs_points_page_list_matches_json_file(server: ModuleType):
    """La liste transmise est celle du fichier JSON : mêmes clubs, mêmes points,
    même ordre, rien de plus.
    """
    _, context = _get_clubs_points_page(server)

    expected = [{"name": club["name"], "points": club["points"]} for club in CLUBS]
    assert context["clubs"] == expected


def test_clubs_points_page_does_not_show_any_email(server: ModuleType):
    """Confidentialité : aucune adresse email n'est transmise au gabarit ni
    présente dans la page reçue par le visiteur.
    """
    response, context = _get_clubs_points_page(server)

    page = response.get_data(as_text=True)
    for club in context["clubs"]:
        assert "email" not in club
    for club in CLUBS:
        assert club["email"] not in page
    assert "@" not in page
