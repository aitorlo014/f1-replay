import argparse

from f1replay import storage
from f1replay.config import ENDPOINTS
from f1replay.ingest import openf1


def find_session_key(year: int, gp: str) -> int:
    """Busca la carrera de ese GP y devuelve su session_key."""
    sessions = openf1.fetch("sessions", year=year, session_name="Race")
    gp = gp.lower()

    for s in sessions:
        campos = (s.get("location"), s.get("circuit_short_name"), s.get("country_name"))
        if any(c and gp in c.lower() for c in campos):
            return s["session_key"]

    disponibles = sorted({s.get("location", "?") for s in sessions})
    raise SystemExit(f"No encuentro '{gp}' en {year}. Disponibles: {', '.join(disponibles)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga los datos de una carrera.")
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--gp", type=str, required=True)
    args = parser.parse_args()

    session_key = find_session_key(args.year, args.gp)
    session_name = f"{args.year}_{args.gp.lower()}"
    print(f"Sesión {session_name} (session_key={session_key})")

    for endpoint in ENDPOINTS:
        if storage.exists(session_name, endpoint):
            print(f"  {endpoint}: ya en caché, me lo salto")
            continue
        data = openf1.fetch(endpoint, session_key=session_key)
        storage.save_raw(session_name, endpoint, data)
        print(f"  {endpoint}: {len(data)} registros guardados")


if __name__ == "__main__":
    main()