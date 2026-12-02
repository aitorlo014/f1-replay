from f1replay.ingest import openf1


class FakeResponse:
    status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return [{"session_key": 1}]


def test_fetch_devuelve_json(monkeypatch):
    monkeypatch.setattr(openf1.requests, "get", lambda *a, **k: FakeResponse())
    monkeypatch.setattr(openf1.time, "sleep", lambda s: None)

    assert openf1.fetch("sessions", year=2024) == [{"session_key": 1}]