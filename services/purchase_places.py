"""Réservation de places d'un club pour une compétition."""

from datetime import datetime

from flask import request

from services.bookings import load_bookings, save_bookings
from services.clubs import load_clubs, save_clubs
from services.competitions import is_past, load_competitions, save_competitions
from services.redirection_errors import (
    redirect_to_index_with_error,
    redirect_to_welcome_with_message,
)

MAX_CLUB_COMPETITION_PLACES = 12

UNKNOWN_CLUB_MESSAGE = "Unknown club."
UNKNOWN_COMPETITION_MESSAGE = "Unknown competition."
PAST_COMPETITION_MESSAGE = "This competition is over."
NOT_ENOUGH_PLACES_MESSAGE = "Not enough places."
NOT_ENOUGH_POINTS_MESSAGE = "Not enough points."
MINIMUM_ORDER_MESSAGE = "Please order at least one place."
ORDER_LIMIT_MESSAGE = (
    f"Limit of {MAX_CLUB_COMPETITION_PLACES} places per order exceeded."
)
TOTAL_LIMIT_MESSAGE = (
    "Limit of {max} places ordered in total exceeded. "
    "Already ordered: {ordered_places}."
)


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


def subtract(available: int, requested: int) -> int | None:
    """Retourne ``available - requested``, ou None si c'est négatif."""
    remaining = available - requested
    if remaining < 0:
        return None
    return remaining


def has_enough_points(club: dict, places_required: int) -> bool:
    """Indique si les points du club couvrent les places demandées.

    Une place coûte un point.
    """
    return subtract(club["points"], places_required) is not None


def club_ordered_places(
    bookings: list[dict], club_name: str, competition_name: str
) -> int:
    """Retourne le total des places déjà commandées par le club.

    Agrège les réservations du club pour cette compétition.
    """
    key = (club_name, competition_name)
    return sum(
        booking["ordered_places"]
        for booking in bookings
        if (booking["club_name"], booking["competition_name"]) == key
    )


def update_purchased_data(
    clubs: list[dict],
    competitions: list[dict],
    bookings: list[dict],
    club: dict,
    competition: dict,
    places_required: int,
    remaining_places: int,
):
    """Met à jour les données après une réservation et les sauvegarde.

    Les places de la compétition passent à ``remaining_places``, le club
    perd un point par place demandée et la réservation est ajoutée à
    ``bookings``. Les trois fichiers JSON sont réécrits.
    """
    competition["numberOfPlaces"] = remaining_places
    club["points"] = subtract(club["points"], places_required)
    bookings.append(
        {
            "club_name": club["name"],
            "competition_name": competition["name"],
            "ordered_places": places_required,
            "ordered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    save_clubs(clubs)
    save_competitions(competitions)
    save_bookings(bookings)


def purchase_places():
    """Réserve les places demandées par un club pour une compétition.

    La commande (au moins une place, au plus la limite) est contrôlée en
    premier, avant toute lecture de données ; le total déjà commandé par le
    club en dernier.

    Après le POST, toujours une redirection (Post/Redirect/Get) vers la page
    welcome du club, avec le message du refus ou du succès : rafraîchir la
    page ne renvoie pas la commande. Seul un club inconnu renvoie à
    l'accueil.
    """
    club_name = request.form["club"]
    placesRequired = int(request.form["places"])
    if placesRequired <= 0:
        return redirect_to_welcome_with_message(
            club_name, MINIMUM_ORDER_MESSAGE
        )

    if placesRequired > MAX_CLUB_COMPETITION_PLACES:
        return redirect_to_welcome_with_message(club_name, ORDER_LIMIT_MESSAGE)

    clubs = load_clubs()
    competitions = load_competitions()
    competition = find_competition(competitions, request.form["competition"])
    if competition is None:
        return redirect_to_welcome_with_message(
            club_name, UNKNOWN_COMPETITION_MESSAGE
        )

    if is_past(competition):
        return redirect_to_welcome_with_message(
            club_name, PAST_COMPETITION_MESSAGE
        )

    club = find_club(clubs, club_name)
    if club is None:
        return redirect_to_index_with_error(UNKNOWN_CLUB_MESSAGE)

    if not has_enough_points(club, placesRequired):
        return redirect_to_welcome_with_message(
            club_name, NOT_ENOUGH_POINTS_MESSAGE
        )

    remaining_places = subtract(competition["numberOfPlaces"], placesRequired)
    if remaining_places is None:
        return redirect_to_welcome_with_message(
            club_name, NOT_ENOUGH_PLACES_MESSAGE
        )

    bookings = load_bookings()
    ordered_places = club_ordered_places(
        bookings, club["name"], competition["name"]
    )
    if ordered_places + placesRequired > MAX_CLUB_COMPETITION_PLACES:
        return redirect_to_welcome_with_message(
            club_name,
            TOTAL_LIMIT_MESSAGE.format(
                max=MAX_CLUB_COMPETITION_PLACES, ordered_places=ordered_places
            ),
        )

    update_purchased_data(
        clubs,
        competitions,
        bookings,
        club,
        competition,
        placesRequired,
        remaining_places,
    )

    return redirect_to_welcome_with_message(
        club_name,
        f"Great-booking complete! You booked {placesRequired} place(s).",
    )
