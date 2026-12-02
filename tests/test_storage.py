from f1replay import storage


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    data = [{"lap_number": 1, "lap_duration": 85.3}]

    storage.save_raw("2024_monza", "laps", data)

    assert storage.exists("2024_monza", "laps")
    assert storage.load_raw("2024_monza", "laps") == data


def test_exists_false_when_not_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)

    assert not storage.exists("2024_monza", "laps")