import json
from pathlib import Path

from f1replay.config import RAW_DIR


def raw_path(session_name: str, endpoint: str) -> Path:
    """Ruta del fichero: data/raw/<session_name>/<endpoint>.json"""
    return RAW_DIR / session_name / f"{endpoint}.json"


def exists(session_name: str, endpoint: str) -> bool:
    return raw_path(session_name, endpoint).exists()


def save_raw(session_name: str, endpoint: str, data: list[dict]) -> None:
    path = raw_path(session_name, endpoint)
    path.parent.mkdir(parents=True, exist_ok=True)   # crea la carpeta si no existe
    path.write_text(json.dumps(data), encoding="utf-8")


def load_raw(session_name: str, endpoint: str) -> list[dict]:
    return json.loads(raw_path(session_name, endpoint).read_text(encoding="utf-8"))