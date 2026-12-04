import json
from pathlib import Path

import pandas as pd

from f1replay.config import RAW_DIR


def raw_path(session_name: str, endpoint: str) -> Path:
    """Ruta del fichero: data/raw/<session_name>/<endpoint>.json"""
    return RAW_DIR / session_name / f"{endpoint}.json"


def exists(session_name: str, endpoint: str) -> bool:
    return raw_path(session_name, endpoint).exists()


def save_raw(session_name: str, endpoint: str, data: list[dict]) -> None:
    path = raw_path(session_name, endpoint)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def load_raw(session_name: str, endpoint: str) -> list[dict]:
    """Lee el JSON de raw/ tal cual, sin convertir nada."""
    return json.loads(raw_path(session_name, endpoint).read_text(encoding="utf-8"))


def load_df(session_name: str, endpoint: str, date_col: str | None = None) -> pd.DataFrame:
    """Lee un endpoint de raw/ y lo devuelve como DataFrame con fechas reales y ordenado."""
    df = pd.DataFrame(load_raw(session_name, endpoint))
    if date_col and date_col in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], utc=True, format="ISO8601")
        df = df.sort_values(date_col).reset_index(drop=True)
    return df