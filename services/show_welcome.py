"""Affichage de la page welcome d'un club."""
from flask import render_template

from services.competitions import upcoming_competitions
from services.purchase_places import UNKNOWN_CLUB_MESSAGE, find_club
from services.redirection_errors import redirect_to_index_with_error


def show_welcome(clubs: list[dict], competitions: list[dict], club_name: str):
    """Affiche la page welcome du club, cible des redirections après le login et après un achat.

    Club inconnu : retour à l'accueil avec un message d'erreur. Seules les
    compétitions à venir sont affichées.
    """
    club = find_club(clubs, club_name)
    if club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)

    return render_template(
        "welcome.html",
        club=club,
        competitions=upcoming_competitions(competitions),
    )
