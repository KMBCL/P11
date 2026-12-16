"""Fixtures partagées par les tests fonctionnels (Playwright)."""
import importlib
import json
import sys
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server


def _write_json(path: Path, key: str, content: list[dict]):
    """Écrit ``content`` dans le fichier JSON ``path`` sous la clé ``key``."""
    path.write_text(json.dumps({key: content}), encoding="utf-8")


@pytest.fixture
def live_server(
    request: pytest.FixtureRequest,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Lancer la vraie application sur un vrai serveur HTTP, sur des JSON isolés.

    Les données sont les constantes ``CLUBS``, ``COMPETITIONS`` et
    ``BOOKINGS`` (vide par défaut) du module de test, écrites dans
    ``tmp_path / "data"``. Le serveur écoute sur un port libre de
    ``127.0.0.1`` ; la fixture fournit son adresse de base.
    """
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    _write_json(data_dir / "clubs.json", "clubs", request.module.CLUBS)
    _write_json(data_dir / "competitions.json", "competitions", request.module.COMPETITIONS)
    _write_json(data_dir / "bookings.json", "bookings", getattr(request.module, "BOOKINGS", []))
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("server", None)
    server = importlib.import_module("server")

    http_server = make_server("127.0.0.1", 0, server.app, threaded=True)
    thread = threading.Thread(target=http_server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{http_server.server_port}"
    http_server.shutdown()
    thread.join()
    sys.modules.pop("server", None)
