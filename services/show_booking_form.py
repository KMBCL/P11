"""Affichage du formulaire de réservation d'un club pour une compétition."""
from flask import render_template

from services.purchase_places import (
    MAX_CLUB_COMPETITION_PLACES,
    UNKNOWN_CLUB_MESSAGE,
    UNKNOWN_COMPETITION_MESSAGE,
    find_club,
    find_competition,
)
from services.redirection_errors import (
    redirect_to_index_with_error,
    redirect_to_welcome_with_message,
)


def show_booking_form(
    clubs: list[dict],
    competitions: list[dict],
    competition_name: str,
    club_name: str,
):
    """Affiche le formulaire de réservation du club pour la compétition.

    Le club est contrôlé en premier : sans club connu, pas de page welcome
    vers laquelle revenir, donc retour à l'accueil. Compétition inconnue :
    retour à la page welcome du club. Le champ places est borné par
    ``MAX_CLUB_COMPETITION_PLACES``.
    """
    club = find_club(clubs, club_name)
    if club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)

    competition = find_competition(competitions, competition_name)
    if competition is None:
        return redirect_to_welcome_with_message(
            club_name, UNKNOWN_COMPETITION_MESSAGE
        )

    return render_template(
        "booking.html",
        club=club,
        competition=competition,
        max_places=MAX_CLUB_COMPETITION_PLACES,
    )
