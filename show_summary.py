"""Affichage du récapitulatif d'un club après son login."""
from flask import render_template, request

from competitions import upcoming_competitions
from email_validation import is_valid_email
from redirection_errors import redirect_to_index_with_error

INVALID_EMAIL_MESSAGE = "Invalid email address."


def show_summary(clubs: list[dict], competitions: list[dict]):
    """Affiche le récapitulatif du club correspondant à l'email saisi.

    Le format de l'email est vérifié côté serveur. Si l'email est invalide
    ou inconnu, renvoie à l'accueil avec un message d'erreur. Seules les
    compétitions à venir sont affichées.
    """
    email = request.form.get("email", "")
    matching_clubs = [club for club in clubs if club["email"] == email]
    if not is_valid_email(email) or not matching_clubs:
        return redirect_to_index_with_error(INVALID_EMAIL_MESSAGE)
    return render_template(
        "welcome.html",
        club=matching_clubs[0],
        competitions=upcoming_competitions(competitions),
    )
