"""Application Flask GUDLFT : routes de login, de réservation et de logout.

Les clubs et compétitions sont chargés une fois, au démarrage, depuis
``data/``.
"""
from flask import Flask, render_template, redirect, url_for
from services.clubs import load_clubs
from services.competitions import load_competitions
from services.purchase_places import purchase_places
from services.show_booking_form import show_booking_form
from services.show_summary import show_summary
from services.show_welcome import show_welcome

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
    """Page welcome du club en GET : délègue à ``show_welcome``."""
    return show_welcome(clubs, competitions, club)


@app.route("/book/<competition>/<club>")
def book(competition, club):
    """Page de réservation : délègue à ``show_booking_form``."""
    return show_booking_form(clubs, competitions, competition, club)


@app.route("/purchasePlaces", methods=["POST"])
def purchasePlaces():
    """Route de réservation : délègue à ``purchase_places``."""
    return purchase_places(clubs, competitions)


# TODO: Add route for points display


@app.route("/logout")
def logout():
    """Déconnexion : retour à la page d'accueil."""
    return redirect(url_for("index"))
