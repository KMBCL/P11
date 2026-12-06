"""Tests de la validation du format des adresses email."""
from email_validation import is_valid_email


def test_well_formed_email_is_valid():
    """Une adresse bien écrite est reconnue comme valide."""
    assert is_valid_email("john@simplylift.co") is True


def test_malformed_email_is_rejected():
    """Une adresse mal écrite (sans « @ ») est refusée."""
    assert is_valid_email("john.simplylift.co") is False
