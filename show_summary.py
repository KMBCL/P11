"""Affichage du récapitulatif d'un club après son login."""
from flask import flash, redirect, render_template, request, url_for


def show_summary(clubs, competitions):
    """Affiche le récapitulatif du club correspondant à l'email saisi.

    Si l'email est inconnu, renvoie à l'accueil avec un message d'erreur.
    """
    matching_clubs = [
        club for club in clubs if club["email"] == request.form["email"]
    ]
    if not matching_clubs:
        flash("Invalid email address.")
        return redirect(url_for("index"))
    return render_template(
        "welcome.html", club=matching_clubs[0], competitions=competitions
    )
