"""Réservation de places d'un club pour une compétition."""

from flask import flash, render_template, request

from redirection_errors import redirect_to_index_with_error

UNKNOWN_CLUB_MESSAGE = "Unknown club."


def find_club(clubs: list[dict], name: str) -> dict | None:
    """Retourne le club portant ce nom, ou None s'il n'existe pas."""
    matching_clubs = [club for club in clubs if club["name"] == name]
    if not matching_clubs:
        return None
    return matching_clubs[0]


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
    if club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)

    placesRequired = int(request.form["places"])
    competition["numberOfPlaces"] = (
        int(competition["numberOfPlaces"]) - placesRequired
    )
    flash("Great-booking complete!")
    return render_template(
        "welcome.html", club=club, competitions=competitions
    )
