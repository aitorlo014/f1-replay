import pandas as pd

from f1replay import storage

SESSION = "2024_monza"


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    data = [{"lap_number": 1, "lap_duration": 85.3}]

    storage.save_raw(SESSION, "laps", data)

    assert storage.exists(SESSION, "laps")
    assert storage.load_raw(SESSION, "laps") == data


def test_exists_false_when_not_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)

    assert not storage.exists(SESSION, "laps")


def test_save_raw_creates_missing_folders(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path / "no" / "existe")

    storage.save_raw(SESSION, "laps", [])

    assert storage.exists(SESSION, "laps")


def test_load_df_converts_dates_to_datetime_utc(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    storage.save_raw(
        SESSION,
        "position",
        [{"date": "2024-09-01T13:03:00+00:00", "position": 1}],
    )

    df = storage.load_df(SESSION, "position", date_col="date")

    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert str(df["date"].dt.tz) == "UTC"


def test_load_df_sorts_by_date(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    storage.save_raw(
        SESSION,
        "position",
        [
            {"date": "2024-09-01T13:03:02+00:00", "position": 3},
            {"date": "2024-09-01T13:03:00+00:00", "position": 1},
            {"date": "2024-09-01T13:03:01+00:00", "position": 2},
        ],
    )

    df = storage.load_df(SESSION, "position", date_col="date")

    assert df["position"].tolist() == [1, 2, 3]
    assert df["date"].is_monotonic_increasing


def test_load_df_accepts_dates_with_and_without_microseconds(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    storage.save_raw(
        SESSION,
        "position",
        [
            {"date": "2024-09-01T13:03:01+00:00", "position": 2},
            {"date": "2024-09-01T13:03:00.500000+00:00", "position": 1},
        ],
    )

    df = storage.load_df(SESSION, "position", date_col="date")

    assert df["position"].tolist() == [1, 2]


def test_load_df_without_date_col_keeps_data_as_is(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    data = [
        {"date": "2024-09-01T13:03:02+00:00", "position": 3},
        {"date": "2024-09-01T13:03:00+00:00", "position": 1},
    ]
    storage.save_raw(SESSION, "position", data)

    df = storage.load_df(SESSION, "position")

    assert df["position"].tolist() == [3, 1]
    assert not pd.api.types.is_datetime64_any_dtype(df["date"])


def test_load_df_ignores_date_col_that_does_not_exist(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    storage.save_raw(SESSION, "drivers", [{"driver_number": 16}])

    df = storage.load_df(SESSION, "drivers", date_col="date")

    assert df["driver_number"].tolist() == [16]


def test_load_df_does_not_modify_the_raw_file(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "RAW_DIR", tmp_path)
    data = [
        {"date": "2024-09-01T13:03:02+00:00", "position": 3},
        {"date": "2024-09-01T13:03:00+00:00", "position": 1},
    ]
    storage.save_raw(SESSION, "position", data)

    storage.load_df(SESSION, "position", date_col="date")

    assert storage.load_raw(SESSION, "position") == data