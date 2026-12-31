"""Basic tests for cleaning and SQLite duplicate prevention."""
import pandas as pd

from weather_pipeline.database import load_weather, save_weather
from weather_pipeline.transform import transform_weather


def test_transform_deduplicates_and_drops_invalid_rows():
    records = [
        {"city": " Surat ", "observed_at": "2025-01-01T10:00", "temperature_c": "30", "humidity_pct": 60, "wind_speed_kmh": 8},
        {"city": "Surat", "observed_at": "2025-01-01T10:00", "temperature_c": 31, "humidity_pct": 61, "wind_speed_kmh": 9},
        {"city": "Mumbai", "observed_at": "bad-time", "temperature_c": 25, "humidity_pct": 70, "wind_speed_kmh": 10},
    ]
    result = transform_weather(records)
    assert len(result) == 1
    assert result.iloc[0]["city"] == "Surat"
    assert result.iloc[0]["temperature_c"] == 31


def test_transform_fills_missing_value_from_same_city():
    result = transform_weather([
        {"city": "Delhi", "observed_at": "2025-01-01T10:00", "temperature_c": None, "humidity_pct": 50, "wind_speed_kmh": 4},
        {"city": "Delhi", "observed_at": "2025-01-01T11:00", "temperature_c": 22, "humidity_pct": 52, "wind_speed_kmh": 5},
    ])
    assert result["temperature_c"].tolist() == [22, 22]


def test_sqlite_ignores_duplicate_city_timestamp(tmp_path):
    frame = pd.DataFrame([{
        "city": "Bangalore", "observed_at": pd.Timestamp("2025-01-01T00:00:00Z"),
        "temperature_c": 20.0, "humidity_pct": 55.0, "wind_speed_kmh": 6.0,
    }])
    db_path = tmp_path / "test.db"
    assert save_weather(frame, db_path) == 1
    assert save_weather(frame, db_path) == 0
    assert len(load_weather(db_path)) == 1
