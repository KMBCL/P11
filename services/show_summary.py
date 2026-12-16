"""Affichage du récapitulatif d'un club après son login."""
from flask import redirect, request, url_for

from services.email_validation import is_valid_email
from services.redirection_errors import redirect_to_index_with_error

INVALID_EMAIL_MESSAGE = "Invalid email address."


def show_summary(clubs: list[dict]):
    """Connecte le club correspondant à l'email saisi.

    Le format de l'email est vérifié côté serveur. Si l'email est invalide
    ou inconnu, renvoie à l'accueil avec un message d'erreur. Sinon,
    redirige (Post/Redirect/Get) vers la page welcome du club : rafraîchir
    la page ne renvoie pas le login.
    """
    email = request.form.get("email", "")
    matching_clubs = [club for club in clubs if club["email"] == email]
    if not is_valid_email(email) or not matching_clubs:
        return redirect_to_index_with_error(INVALID_EMAIL_MESSAGE)
    return redirect(url_for("welcome", club=matching_clubs[0]["name"]))
