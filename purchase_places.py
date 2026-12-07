"""Réservation de places d'un club pour une compétition."""
from flask import flash, render_template, request


def find_club(clubs: list[dict], name: str) -> dict:
    """Retourne le club portant ce nom."""
    return [club for club in clubs if club["name"] == name][0]


def find_competition(competitions: list[dict], name: str) -> dict:
    """Retourne la compétition portant ce nom."""
    return [
        competition
        for competition in competitions
        if competition["name"] == name
    ][0]


def purchase_places(clubs: list[dict], competitions: list[dict]):
    """Réserve les places demandées par un club pour une compétition."""
    competition = find_competition(competitions, request.form["competition"])
    club = find_club(clubs, request.form["club"])
    placesRequired = int(request.form["places"])
    competition["numberOfPlaces"] = (
        int(competition["numberOfPlaces"]) - placesRequired
    )
    flash("Great-booking complete!")
    return render_template(
        "welcome.html", club=club, competitions=competitions
    )
