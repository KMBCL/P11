"""Scénario Locust : mesure du temps de réponse du parcours de réservation.

Lancé par ``run_load_test.py``, qui prépare les données isolées et fournit
leur dossier dans la variable d'environnement ``LOAD_TEST_DATA_DIR``. Ce
dossier ne sert qu'à connaître les emails des clubs pour le login.

Parcours d'une secrétaire, comme dans le cahier des charges :
1. elle ouvre la page de login ;
2. elle se connecte et arrive sur la page welcome, qui affiche les
   compétitions à venir ;
3. elle en choisit une, **lue sur la page** (lien « Book Places ») ;
4. elle achète ``PLACES_PER_ORDER`` places (une place coûte un point) ;
5. elle est redirigée sur la page welcome.
Elle recommence ``PURCHASES_PER_USER`` fois, puis s'arrête.

Six utilisateurs simulés, un club chacun. Ils se connectent en même temps (le
login ne fait que lire), puis réservent l'un après l'autre : un verrou
(``BOOKING_LOCK``) n'autorise qu'une réservation à la fois, car les écritures
simultanées dans les JSON ne sont pas gérées.

Seuils des spécifications : chargement d'une page < 5 s, mise à jour des
points < 2 s.
"""
import itertools
import json
import os
import random
import re
from pathlib import Path
from urllib.parse import quote, unquote

from gevent.lock import Semaphore
from locust import HttpUser, between, task
from locust.exception import StopUser

PAGE_LOAD_LIMIT_MS = 5000
UPDATE_LIMIT_MS = 2000
PLACES_PER_ORDER = 6
PURCHASES_PER_USER = 2
SUCCESS_MESSAGE = "Great-booking complete!"

# Lien « Book Places » de la page welcome : /book/<compétition>/<club>.
BOOK_LINK = re.compile(r'href="(/book/[^"]+)"')

# Clubs lus une fois : leurs emails servent au login.
DATA_DIR = Path(os.environ["LOAD_TEST_DATA_DIR"])
CLUBS = json.loads((DATA_DIR / "clubs.json").read_text(encoding="utf-8"))["clubs"]

# Attribution d'un club par utilisateur simulé (1er utilisateur -> 1er club...).
_club_indexes = itertools.count()
_finished_users = itertools.count(1)

# Une seule réservation à la fois, tous utilisateurs confondus.
BOOKING_LOCK = Semaphore()


def check_duration(response, limit_ms: int):
    """Marque la requête en échec si elle dépasse ``limit_ms`` millisecondes.

    Le temps est celui que mesure Locust, redirections comprises.
    """
    duration_ms = response.request_meta["response_time"]
    if duration_ms > limit_ms:
        response.failure(f"{duration_ms:.0f} ms > {limit_ms} ms")


def competition_name_of(book_path: str) -> str:
    """Retourne le nom de la compétition d'un lien ``/book/<compétition>/<club>``."""
    return unquote(book_path.split("/")[2])


class SecretaryUser(HttpUser):
    """Secrétaire d'un club qui réserve sur les compétitions de sa page welcome."""

    wait_time = between(1, 2)

    def on_start(self):
        """Choisit son club, ouvre la page de login, puis se connecte."""
        self.club = CLUBS[next(_club_indexes) % len(CLUBS)]
        self.welcome_path = f"/welcome/{quote(self.club['name'])}"
        self.purchases_left = PURCHASES_PER_USER
        self.book_paths = []

        self.open_login_page()
        self.log_in()

    @task
    def book_a_competition(self):
        """Réserve sur une compétition de la page, ou s'arrête si tout est fait.

        La réservation attend son tour : une seule à la fois.
        """
        if self.purchases_left == 0 or not self.book_paths:
            self.finish()
        self.purchases_left -= 1
        with BOOKING_LOCK:
            self.book(random.choice(self.book_paths))

    def book(self, book_path: str):
        """Enchaîne les trois étapes d'une réservation, chacune mesurée."""
        competition = competition_name_of(book_path)

        self.open_booking_page(book_path)
        self.purchase(competition)
        self.return_to_welcome_page()

    def open_login_page(self):
        """Ouvre la page de login."""
        with self.client.get(
            "/", name="/ (login page)", catch_response=True
        ) as response:
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    def log_in(self):
        """Envoie l'email du club : arrive sur la page welcome (redirection suivie)."""
        with self.client.post(
            "/showSummary",
            data={"email": self.club["email"]},
            name="/showSummary (login)",
            catch_response=True,
        ) as response:
            self.read_competitions(response)
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    def open_booking_page(self, book_path: str):
        """Clique sur « Book Places » : ouvre la page de réservation."""
        with self.client.get(
            book_path,
            name="/book/[competition]/[club]",
            catch_response=True,
        ) as response:
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    def purchase(self, competition: str):
        """Envoie le formulaire d'achat ; la redirection n'est pas suivie.

        Seul le POST est mesuré : c'est la mise à jour des points.
        """
        with self.client.post(
            "/purchasePlaces",
            data={
                "club": self.club["name"],
                "competition": competition,
                "places": PLACES_PER_ORDER,
            },
            allow_redirects=False,
            catch_response=True,
        ) as response:
            if response.status_code != 302:
                response.failure(f"statut {response.status_code}, 302 attendu")
            check_duration(response, UPDATE_LIMIT_MS)

    def return_to_welcome_page(self):
        """Revient sur la page welcome, qui affiche le résultat de l'achat.

        Un refus (points, places, limite de 12) est un échec du scénario.
        """
        with self.client.get(
            self.welcome_path,
            name="/welcome/[club] (after purchase)",
            catch_response=True,
        ) as response:
            self.read_competitions(response)
            if SUCCESS_MESSAGE not in response.text:
                response.failure("réservation refusée")
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    def read_competitions(self, response):
        """Mémorise les liens de réservation affichés par la page welcome."""
        self.book_paths = BOOK_LINK.findall(response.text)
        if not self.book_paths:
            response.failure("aucune compétition affichée")

    def finish(self):
        """Arrête cet utilisateur ; le dernier arrêté termine le test."""
        if next(_finished_users) == self.environment.runner.target_user_count:
            self.environment.runner.quit()
        raise StopUser()
