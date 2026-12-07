"""Réservation de places d'un club pour une compétition."""

from flask import flash, render_template, request

from clubs import save_clubs
from competitions import save_competitions
from redirection_errors import redirect_to_index_with_error

UNKNOWN_CLUB_MESSAGE = "Unknown club."
UNKNOWN_COMPETITION_MESSAGE = "Unknown competition."
NOT_ENOUGH_PLACES_MESSAGE = "Not enough places."
NOT_ENOUGH_POINTS_MESSAGE = "Not enough points."


def find_club(clubs: list[dict], name: str) -> dict | None:
    """Retourne le club portant ce nom, ou None s'il n'existe pas."""
    matching_clubs = [club for club in clubs if club["name"] == name]
    if not matching_clubs:
        return None
    return matching_clubs[0]


def find_competition(competitions: list[dict], name: str) -> dict | None:
    """Retourne la compétition portant ce nom, ou None si elle n'existe pas."""
    matching_competitions = [
        competition for competition in competitions if competition["name"] == name
    ]
    if not matching_competitions:
        return None
    return matching_competitions[0]


def subtract(available: int | str, requested: int) -> int | None:
    """Retourne ``available - requested``, ou None si c'est négatif."""
    remaining = int(available) - requested
    if remaining < 0:
        return None
    return remaining


def has_enough_points(club: dict, places_required: int) -> bool:
    """Indique si les points du club couvrent les places demandées.

    Une place coûte un point.
    """
    return subtract(club["points"], places_required) is not None


def update_purchased_data(
    clubs: list[dict],
    competitions: list[dict],
    club: dict,
    competition: dict,
    places_required: int,
    remaining_places: int,
):
    """Met à jour les données après une réservation et les sauvegarde.

    Les places de la compétition passent à ``remaining_places`` et le club
    perd un point par place demandée. Les deux fichiers JSON sont réécrits.
    """
    competition["numberOfPlaces"] = remaining_places
    club["points"] = subtract(club["points"], places_required)
    save_clubs(clubs)
    save_competitions(competitions)


def purchase_places(clubs: list[dict], competitions: list[dict]):
    """Réserve les places demandées par un club pour une compétition."""
    competition = find_competition(competitions, request.form["competition"])
    if competition is None:
        return redirect_to_index_with_error(UNKNOWN_COMPETITION_MESSAGE)

    club = find_club(clubs, request.form["club"])
    if club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)

    placesRequired = int(request.form["places"])
    if not has_enough_points(club, placesRequired):
        return redirect_to_index_with_error(NOT_ENOUGH_POINTS_MESSAGE)

    remaining_places = subtract(competition["numberOfPlaces"], placesRequired)
    if remaining_places is None:
        return redirect_to_index_with_error(NOT_ENOUGH_PLACES_MESSAGE)

    update_purchased_data(
        clubs,
        competitions,
        club,
        competition,
        placesRequired,
        remaining_places,
    )

    flash("Great-booking complete!")
    return render_template("welcome.html", club=club, competitions=competitions)
