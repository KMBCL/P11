"""Redirections avec message d'erreur."""
from flask import flash, redirect, url_for


def redirect_to_index_with_error(message):
    """Affiche le message d'erreur et renvoie à la page d'accueil."""
    flash(message)
    return redirect(url_for("index"))


def redirect_to_welcome_with_message(club_name: str, message: str):
    """Affiche le message et renvoie à la page welcome du club (en GET)."""
    flash(message)
    return redirect(url_for("welcome", club=club_name))
