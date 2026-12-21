"""Affichage de la page publique des points des clubs."""

from flask import render_template

from services.clubs import load_clubs


def clubs_points():
    """Affiche le nom et les points de chaque club, sans connexion.

    Seuls le nom et les points sont transmis au gabarit : les emails, qui
    servent au login, ne quittent jamais ce service.
    """
    clubs = load_clubs()
    points_by_club = [{"name": club["name"], "points": club["points"]} for club in clubs]
    return render_template("clubs_points.html", clubs=points_by_club)
