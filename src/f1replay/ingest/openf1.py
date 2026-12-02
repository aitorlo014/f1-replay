import time

import requests

from f1replay.config import (
    OPENF1_BASE_URL,
    REQUEST_PAUSE_SECONDS,
    REQUEST_TIMEOUT_SECONDS,
)

MAX_RETRIES = 3


def fetch(endpoint: str, **params) -> list[dict]:
    url = f"{OPENF1_BASE_URL}/{endpoint}"

    for attempt in range(1, MAX_RETRIES + 1):
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)

        if response.status_code == 429:
            time.sleep(attempt * 2)
            continue

        response.raise_for_status()
        time.sleep(REQUEST_PAUSE_SECONDS)
        return response.json()

    raise RuntimeError(f"Demasiados reintentos pidiendo {endpoint}")