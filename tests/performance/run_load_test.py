"""Exécute le test de charge Locust sur une copie isolée des données.

Usage, depuis ``Python_Testing/`` : ``python tests/performance/run_load_test.py``

Le test est joué plusieurs fois, avec de plus en plus de compétitions à venir
(20, 60 puis 180), pour voir comment les temps de réponse montent avec le
nombre de compétitions à charger.

Étapes :
1. crée un dossier horodaté à côté du dépôt (jamais dans le dépôt) ;
2. pour chaque palier, y écrit les données de test : 6 clubs à 1000 points,
   les compétitions à venir du palier, 18 compétitions passées, aucune
   réservation ;
3. lance le serveur Flask avec le dossier du palier comme dossier courant,
   pour que les réservations écrivent dans ses JSON et pas dans ``data/`` du
   dépôt ;
4. lance Locust (6 utilisateurs connectés en même temps, qui réservent l'un
   après l'autre, 2 achats de 6 places chacun : 12 achats) ;
5. arrête le serveur et affiche l'état final des données ;
6. après le dernier palier, affiche le tableau des temps moyens et écrit la
   courbe de montée en charge (``scaling_report.html``).

Le code de sortie est le plus élevé de ceux de Locust : 1 si une requête a
échoué ou dépassé son seuil.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from scaling_report import format_table, read_stats, write_report

CLUB_COUNT = 6
CLUB_POINTS = 1000
UPCOMING_COMPETITION_COUNTS = (20, 60, 180)
PAST_COMPETITION_COUNT = 18
COMPETITION_PLACES = 1000
USER_COUNT = 6  # valeur par défaut du cahier des charges (guide, 5c)
MAX_RUN_TIME = "2m"  # filet de sécurité : le scénario s'arrête seul bien avant
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Chemins : ce fichier est dans <P11>/Python_Testing/tests/performance/.
PERFORMANCE_DIR = Path(__file__).resolve().parent
REPO_DIR = PERFORMANCE_DIR.parents[1]
ROOT_DIR = REPO_DIR.parent


def write_json(path: Path, key: str, content: list[dict]):
    """Écrit ``content`` dans le fichier JSON ``path`` sous la clé ``key``."""
    path.write_text(json.dumps({key: content}, indent=4), encoding="utf-8")


def build_clubs() -> list[dict]:
    """Retourne les clubs de test, tous dotés de ``CLUB_POINTS`` points."""
    return [
        {"name": f"Load Club {number}", "email": f"club{number}@loadtest.com", "points": CLUB_POINTS}
        for number in range(1, CLUB_COUNT + 1)
    ]


def build_competitions(now: datetime, upcoming_count: int) -> list[dict]:
    """Retourne les compétitions de test : ``upcoming_count`` à venir, puis les passées.

    Les dates sont calculées à partir de ``now`` : une compétition à venir le
    reste, quel que soit le jour où le test est lancé.
    """
    competitions = []
    for number in range(1, upcoming_count + PAST_COMPETITION_COUNT + 1):
        if number <= upcoming_count:
            name, date = f"Upcoming Competition {number}", now + timedelta(days=number)
        else:
            name, date = f"Past Competition {number}", now - timedelta(days=number)
        competitions.append(
            {"name": name, "date": date.strftime(DATE_FORMAT), "numberOfPlaces": COMPETITION_PLACES}
        )
    return competitions


def find_free_port() -> int:
    """Retourne un port TCP libre sur 127.0.0.1."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_server(url: str, timeout_s: float = 15):
    """Attend que le serveur réponde sur ``url``, ou lève une erreur."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError(f"Le serveur ne répond pas sur {url} (voir server.log)")


def print_final_state(data_dir: Path):
    """Affiche le nombre de réservations et les points restants de chaque club."""
    bookings = json.loads((data_dir / "bookings.json").read_text(encoding="utf-8"))["bookings"]
    clubs = json.loads((data_dir / "clubs.json").read_text(encoding="utf-8"))["clubs"]
    print(f"\nRéservations enregistrées : {len(bookings)}")
    for club in clubs:
        print(f"  {club['name']} : {club['points']} points")


def run_step(step_dir: Path, upcoming_count: int) -> int:
    """Joue le test avec ``upcoming_count`` compétitions à venir ; retourne le code de Locust."""
    data_dir = step_dir / "data"
    data_dir.mkdir(parents=True)
    print(f"\n=== {upcoming_count} compétitions à venir ({step_dir}) ===")

    # Données de test : les services lisent et écrivent data/*.json,
    # relativement au dossier courant du serveur.
    write_json(data_dir / "clubs.json", "clubs", build_clubs())
    write_json(data_dir / "competitions.json", "competitions", build_competitions(datetime.now(), upcoming_count))
    write_json(data_dir / "bookings.json", "bookings", [])

    # Serveur Flask : le code vient du dépôt (--app), mais le dossier
    # courant est step_dir, donc les JSON lus et écrits sont ceux de la copie.
    port = find_free_port()
    host = f"http://127.0.0.1:{port}"
    server_log = (step_dir / "server.log").open("w", encoding="utf-8")
    server = subprocess.Popen(
        [sys.executable, "-m", "flask", "--app", str(REPO_DIR / "server.py"), "run", "--port", str(port)],
        cwd=step_dir,
        stdout=server_log,
        stderr=subprocess.STDOUT,
    )
    try:
        wait_for_server(host)

        # Locust sans interface : 6 utilisateurs démarrés d'un coup, qui
        # réservent à tour de rôle. Le scénario s'arrête seul quand chaque
        # utilisateur a fait ses achats. Rapports : locust_report.html et
        # locust_*.csv dans step_dir.
        locust = subprocess.run(
            [
                sys.executable, "-m", "locust",
                "-f", str(PERFORMANCE_DIR / "locustfile.py"),
                "--host", host,
                "--users", str(USER_COUNT),
                "--spawn-rate", str(USER_COUNT),
                "--run-time", MAX_RUN_TIME,
                "--headless",
                "--html", str(step_dir / "locust_report.html"),
                "--csv", str(step_dir / "locust"),
            ],
            env={**os.environ, "LOAD_TEST_DATA_DIR": str(data_dir)},
        )
    finally:
        # Arrêt du serveur, même si Locust ou l'attente ont échoué.
        server.terminate()
        server.wait()
        server_log.close()

    print_final_state(data_dir)
    return locust.returncode


def main() -> int:
    """Joue un test par palier, puis affiche le tableau et écrit la courbe."""
    # Dossier de travail horodaté, à la racine P11 (hors du dépôt git).
    run_dir = ROOT_DIR / f"load_test_{datetime.now():%Y-%m-%d_%H-%M-%S}"
    run_dir.mkdir()

    return_codes = []
    results = {}
    for upcoming_count in UPCOMING_COMPETITION_COUNTS:
        step_dir = run_dir / f"{upcoming_count}_competitions"
        return_codes.append(run_step(step_dir, upcoming_count))
        results[upcoming_count] = read_stats(step_dir / "locust_stats.csv")

    print("\nTemps moyen de réponse (ms), par nombre de compétitions à venir :\n")
    print(format_table(results))
    report = run_dir / "scaling_report.html"
    write_report(results, report)
    print(f"\nCourbe de montée en charge : {report}")
    return max(return_codes)


if __name__ == "__main__":
    sys.exit(main())
