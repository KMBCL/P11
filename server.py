"""Application Flask GUDLFT : routes de login, de réservation et de logout.

Les clubs et compétitions sont chargés une fois, au démarrage, depuis
``data/``.
"""
from flask import Flask, render_template, redirect, flash, url_for
from services.clubs import load_clubs
from services.competitions import load_competitions, upcoming_competitions
from services.purchase_places import (
    MAX_CLUB_COMPETITION_PLACES,
    UNKNOWN_CLUB_MESSAGE,
    find_club,
    purchase_places,
)
from services.redirection_errors import redirect_to_index_with_error
from services.show_summary import show_summary

app = Flask(__name__)
app.secret_key = "something_special"

competitions = load_competitions()
clubs = load_clubs()


@app.route("/")
def index():
    """Page d'accueil, avec le formulaire de login par email."""
    return render_template("index.html")


@app.route("/showSummary", methods=["POST"])
def showSummary():
    """Route de login : délègue à ``show_summary``."""
    return show_summary(clubs)


@app.route("/welcome/<club>")
def welcome(club):
    """Page welcome du club en GET, cible des redirections après le login
    et après un achat.

    Club inconnu : retour à l'accueil avec un message d'erreur. Seules les
    compétitions à venir sont affichées.
    """
    found_club = find_club(clubs, club)
    if found_club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)
    return render_template(
        "welcome.html",
        club=found_club,
        competitions=upcoming_competitions(competitions),
    )


@app.route("/book/<competition>/<club>")
def book(competition, club):
    """Page de réservation de places du club pour la compétition."""
    foundClub = [c for c in clubs if c["name"] == club][0]
    foundCompetition = [c for c in competitions if c["name"] == competition][0]
    if foundClub and foundCompetition:
        return render_template(
            "booking.html",
            club=foundClub,
            competition=foundCompetition,
            max_places=MAX_CLUB_COMPETITION_PLACES,
        )
    else:
        flash("Something went wrong-please try again")
        return render_template("welcome.html", club=club, competitions=competitions)


@app.route("/purchasePlaces", methods=["POST"])
def purchasePlaces():
    """Route de réservation : délègue à ``purchase_places``."""
    return purchase_places(clubs, competitions)


# TODO: Add route for points display


@app.route("/logout")
def logout():
    """Déconnexion : retour à la page d'accueil."""
    return redirect(url_for("index"))
