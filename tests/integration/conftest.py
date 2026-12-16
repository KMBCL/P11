"""Fixtures partagées par les tests d'intégration."""
import importlib
import json
import sys
from pathlib import Path

import pytest


def _write_json(path: Path, key: str, content: list[dict]):
    """Écrit ``content`` dans le fichier JSON ``path`` sous la clé ``key``."""
    path.write_text(json.dumps({key: content}), encoding="utf-8")


@pytest.fixture
def server(
    request: pytest.FixtureRequest,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Fournir ``server`` importé à neuf, sur des JSON temporaires isolés.

    Les clubs et compétitions sont ceux des constantes ``CLUBS`` et
    ``COMPETITIONS`` du module de test ; les réservations partent vides.
    Les JSON sont écrits dans ``tmp_path / "data"``, comme dans le projet.
    """
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    _write_json(data_dir / "clubs.json", "clubs", request.module.CLUBS)
    _write_json(
        data_dir / "competitions.json",
        "competitions",
        request.module.COMPETITIONS,
    )
    _write_json(data_dir / "bookings.json", "bookings", [])
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("server", None)
    module = importlib.import_module("server")
    yield module
    sys.modules.pop("server", None)
