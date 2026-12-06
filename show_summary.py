"""Affichage du récapitulatif d'un club après son login."""
from flask import flash, redirect, render_template, request, url_for

from email_validation import is_valid_email


def show_summary(clubs, competitions):
    """Affiche le récapitulatif du club correspondant à l'email saisi.

    Le format de l'email est vérifié côté serveur. Si l'email est invalide
    ou inconnu, renvoie à l'accueil avec un message d'erreur.
    """
    email = request.form.get("email", "")
    if not is_valid_email(email):
        flash("Invalid email address.")
        return redirect(url_for("index"))
    matching_clubs = [club for club in clubs if club["email"] == email]
    if not matching_clubs:
        flash("Invalid email address.")
        return redirect(url_for("index"))
    return render_template(
        "welcome.html", club=matching_clubs[0], competitions=competitions
    )
