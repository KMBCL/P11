"""Redirections avec message d'erreur."""
from flask import flash, redirect, url_for


def redirect_to_index_with_error(message):
    """Affiche le message d'erreur et renvoie à la page d'accueil."""
    flash(message)
    return redirect(url_for("index"))
