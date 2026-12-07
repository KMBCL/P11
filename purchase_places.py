"""Réservation de places d'un club pour une compétition."""
from flask import flash, render_template, request


def purchase_places(clubs: list[dict], competitions: list[dict]):
    """Réserve les places demandées par un club pour une compétition."""
    competition = [
        c for c in competitions if c["name"] == request.form["competition"]
    ][0]
    club = [c for c in clubs if c["name"] == request.form["club"]][0]
    placesRequired = int(request.form["places"])
    competition["numberOfPlaces"] = (
        int(competition["numberOfPlaces"]) - placesRequired
    )
    flash("Great-booking complete!")
    return render_template(
        "welcome.html", club=club, competitions=competitions
    )
