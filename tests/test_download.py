"""Test de la caché del script de descarga, sin red.

Se carga scripts/download_session.py como módulo y se ejecuta su main()
con la API simulada y con un RAW_DIR temporal.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

from f1replay import storage
from f1replay.config import ENDPOINTS
from f1replay.ingest import openf1

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "download_session.py"

SESSIONS = [
    {"session_key": 1234, "location": "Monza", "country_name": "Italy"},
    {"session_key": 9999, "location": "Spa-Francorchamps", "country_name": "Belgium"},
]


def load_script():
    spec = importlib.util.spec_from_file_location("download_session", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def api(tmp_path, monkeypatch):
    """API simulada: cuenta las llamadas y no toca la red ni el data/ real."""
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    calls = []

    def fake_fetch(endpoint, **params):
        calls.append((endpoint, params))
        if endpoint == "sessions":
            return SESSIONS
        return [{"endpoint": endpoint, "session_key": params["session_key"]}]

    monkeypatch.setattr(openf1, "fetch", fake_fetch)
    monkeypatch.setattr(
        sys, "argv", ["download_session.py", "--year", "2024", "--gp", "Monza"]
    )
    return calls


def endpoint_calls(calls):
    """Llamadas de descarga de datos (sin la búsqueda de la sesión)."""
    return [endpoint for endpoint, _ in calls if endpoint != "sessions"]


def test_first_run_downloads_and_saves_every_endpoint(api):
    load_script().main()

    assert endpoint_calls(api) == ENDPOINTS
    for endpoint in ENDPOINTS:
        assert storage.exists("2024_monza", endpoint)


def test_downloads_use_the_session_key_of_the_requested_gp(api):
    load_script().main()

    keys = {params["session_key"] for ep, params in api if ep != "sessions"}
    assert keys == {1234}


def test_second_run_uses_cache_and_does_not_download_again(api):
    script = load_script()
    script.main()
    api.clear()

    script.main()

    assert endpoint_calls(api) == []


def test_only_missing_endpoints_are_downloaded(api):
    script = load_script()
    script.main()
    api.clear()
    storage.raw_path("2024_monza", "laps").unlink()

    script.main()

    assert endpoint_calls(api) == ["laps"]


def test_unknown_gp_exits_with_the_list_of_available_ones(api, monkeypatch):
    monkeypatch.setattr(
        sys, "argv", ["download_session.py", "--year", "2024", "--gp", "Atlantis"]
    )

    with pytest.raises(SystemExit) as error:
        load_script().main()

    assert "Monza" in str(error.value)
    assert endpoint_calls(api) == []