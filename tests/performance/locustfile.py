"""Scénario de charge Locust : 6 secrétaires de club réservent des places.

Lancé par ``run_load_test.py``, qui prépare les données isolées et fournit
leur dossier dans la variable d'environnement ``LOAD_TEST_DATA_DIR``.

Chaque utilisateur simulé prend un club différent, se connecte, puis commande
``PLACES_PER_ORDER`` places (une place coûte un point) sur chacune des
compétitions à venir, et s'arrête. Seuils des spécifications : chargement
d'une page < 5 s, mise à jour des points < 2 s.
"""
import itertools
import json
import os
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from locust import HttpUser, between, task
from locust.exception import StopUser

PAGE_LOAD_LIMIT_MS = 5000
UPDATE_LIMIT_MS = 2000
PLACES_PER_ORDER = 6
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
SUCCESS_MESSAGE = "Great-booking complete!"

# Données lues une fois, avant toute réservation : les clubs et les
# compétitions à venir (celles dont la date n'est pas passée).
DATA_DIR = Path(os.environ["LOAD_TEST_DATA_DIR"])
CLUBS = json.loads((DATA_DIR / "clubs.json").read_text(encoding="utf-8"))["clubs"]
UPCOMING_COMPETITIONS = [
    competition
    for competition in json.loads((DATA_DIR / "competitions.json").read_text(encoding="utf-8"))["competitions"]
    if datetime.strptime(competition["date"], DATE_FORMAT) > datetime.now()
]

# Attribution d'un club par utilisateur simulé (1er utilisateur -> 1er club...).
_club_indexes = itertools.count()
_finished_users = itertools.count(1)


def check_duration(response, limit_ms: int):
    """Marque la requête en échec si elle dépasse ``limit_ms`` millisecondes.

    Le temps est celui que mesure Locust, redirections comprises.
    """
    duration_ms = response.request_meta["response_time"]
    if duration_ms > limit_ms:
        response.failure(f"{duration_ms:.0f} ms > {limit_ms} ms")


class SecretaryUser(HttpUser):
    """Secrétaire d'un club qui réserve sur chaque compétition à venir."""

    wait_time = between(1, 2)

    def on_start(self):
        """Choisit son club et se connecte (POST login puis page welcome)."""
        self.club = CLUBS[next(_club_indexes) % len(CLUBS)]
        self.club_url = quote(self.club["name"])
        self.competitions_to_book = list(UPCOMING_COMPETITIONS)
        with self.client.post(
            "/showSummary",
            data={"email": self.club["email"]},
            name="/showSummary (login)",
            catch_response=True,
        ) as response:
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    @task
    def book_next_competition(self):
        """Réserve sur la prochaine compétition, ou s'arrête si tout est fait."""
        if not self.competitions_to_book:
            self.finish()
        competition = self.competitions_to_book.pop(0)

        # 1. Chargement de la page de réservation.
        with self.client.get(
            f"/book/{quote(competition['name'])}/{self.club_url}",
            name="/book/[competition]/[club]",
            catch_response=True,
        ) as response:
            check_duration(response, PAGE_LOAD_LIMIT_MS)

        # 2. Mise à jour des points : le POST seul, sans suivre la redirection.
        with self.client.post(
            "/purchasePlaces",
            data={
                "club": self.club["name"],
                "competition": competition["name"],
                "places": PLACES_PER_ORDER,
            },
            allow_redirects=False,
            catch_response=True,
        ) as response:
            if response.status_code != 302:
                response.failure(f"statut {response.status_code}, 302 attendu")
            check_duration(response, UPDATE_LIMIT_MS)

        # 3. Chargement de la page welcome, qui affiche le résultat de l'achat :
        #    un refus (points, places, limite de 12) serait un échec du scénario.
        with self.client.get(
            f"/welcome/{self.club_url}",
            name="/welcome/[club] (after purchase)",
            catch_response=True,
        ) as response:
            if SUCCESS_MESSAGE not in response.text:
                response.failure("réservation refusée")
            check_duration(response, PAGE_LOAD_LIMIT_MS)

    def finish(self):
        """Arrête cet utilisateur ; le dernier arrêté termine le test."""
        if next(_finished_users) == self.environment.runner.target_user_count:
            self.environment.runner.quit()
        raise StopUser()
