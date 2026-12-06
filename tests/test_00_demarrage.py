"""Test de démarrage : le projet se lance et la page d'authentification répond.

Nommé ``test_00_*`` pour être exécuté en premier (ordre alphabétique de
pytest). Avec ``pytest -x``, la suite s'arrête si le projet ne démarre pas.
"""
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
STARTUP_TIMEOUT = 15  # seconds


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_flask_run_login_page_returns_200():
    """Lance ``flask run`` et vérifie que la page d'accueil répond 200."""
    port = _free_port()
    url = f"http://127.0.0.1:{port}/"
    env = {**os.environ, "FLASK_APP": "server.py"}

    with tempfile.TemporaryFile(mode="w+") as log:
        # sys.executable: same interpreter (hence same venv) as pytest
        server = subprocess.Popen(
            [sys.executable, "-m", "flask", "run", "--port", str(port)],
            cwd=PROJECT_DIR,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            status = None
            deadline = time.monotonic() + STARTUP_TIMEOUT
            while time.monotonic() < deadline and status is None:
                if server.poll() is not None:
                    break  # server exited: no point waiting
                try:
                    with urllib.request.urlopen(url, timeout=2) as response:
                        status = response.status
                except (urllib.error.URLError, ConnectionError, TimeoutError):
                    time.sleep(0.2)
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
            log.seek(0)
            server_output = log.read()

    assert status == 200, (
        f"Server did not answer 200 on {url}.\n"
        f"Output of flask run:\n{server_output}"
    )
