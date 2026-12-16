"""Tests de la redirection avec message d'erreur."""
from helpers import create_test_app
from services.redirection_errors import redirect_to_index_with_error


def test_redirect_with_error_shows_index_with_message():
    """La page d'accueil répond 200 et affiche le message passé."""
    message = "Message de test"
    app = create_test_app()

    @app.route("/error")
    def error():
        """Appelle la fonction testée."""
        return redirect_to_index_with_error(message)

    response = app.test_client().get("/error", follow_redirects=True)

    assert response.status_code == 200
    assert message in response.get_data(as_text=True)
