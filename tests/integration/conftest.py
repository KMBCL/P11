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
    """Fournir le vrai ``server``, importé à neuf sur des JSON temporaires.

    - Données : ``CLUBS`` et ``COMPETITIONS`` lus dans le module de test
      demandeur (``request.module``) ; réservations vides.
    - JSON écrits dans ``tmp_path / "data"``, puis ``chdir`` dans
      ``tmp_path`` : les chemins relatifs de ``services/``
      (``"data/clubs.json"``…) y pointent, les vraies données restent
      intactes.
    - ``server`` retiré de ``sys.modules`` puis réimporté : il charge ses
      JSON à l'import, un import neuf repart donc d'un état propre.
    - Après le test : ``server`` retiré du cache ; ``monkeypatch``
      rétablit le répertoire courant.
    - Isolation implicite : elle repose sur des chemins relatifs ; un
      chemin absolu dans ``services/`` écrirait dans les vraies données.
    """
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    _write_json(
        data_dir / "clubs.json",
        "clubs",
        request.module.CLUBS,
    )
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
