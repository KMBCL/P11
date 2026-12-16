"""Tests de la validation du format des adresses email."""
import pytest

from services.email_validation import is_valid_email


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("john@simplylift.co", True, id="well_formed_is_valid"),
        pytest.param("john.simplylift.co", False, id="without_at_is_rejected"),
    ],
)
def test_email_format_is_validated(email: str, expected: bool):
    """Une adresse bien écrite est valide ; sans « @ », elle est refusée."""
    assert is_valid_email(email) is expected
