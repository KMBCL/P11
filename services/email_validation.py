"""Validation du format des adresses email."""
import re

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def is_valid_email(email):
    """Indique si la chaîne a la forme d'une adresse email."""
    return EMAIL_PATTERN.fullmatch(email) is not None
