"""Application Flask GUDLFT : routes de login, de réservation et de logout."""

from flask import Flask, render_template, redirect, url_for
from services.clubs_points import clubs_points
from services.purchase_places import purchase_places
from services.show_booking_form import show_booking_form
from services.show_summary import show_summary
from services.show_welcome import show_welcome

app = Flask(__name__)
app.secret_key = "something_special"


@app.route("/")
def index():
    """Page d'accueil, avec le formulaire de login par email."""
    return render_template("index.html")


@app.route("/showSummary", methods=["POST"])
def showSummary():
    """Route de login : délègue à ``show_summary``."""
    return show_summary()


@app.route("/welcome/<club>")
def welcome(club):
    """Page welcome du club en GET : délègue à ``show_welcome``."""
    return show_welcome(club)


@app.route("/book/<competition>/<club>")
def book(competition, club):
    """Page de réservation : délègue à ``show_booking_form``."""
    return show_booking_form(competition, club)


@app.route("/purchasePlaces", methods=["POST"])
def purchasePlaces():
    """Route de réservation : délègue à ``purchase_places``."""
    return purchase_places()


@app.route("/clubsPoints")
def clubsPoints():
    """Page de listes des points des clubs."""
    return clubs_points()


@app.route("/logout")
def logout():
    """Déconnexion : retour à la page d'accueil."""
    return redirect(url_for("index"))
