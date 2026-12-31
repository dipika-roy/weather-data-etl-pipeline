"""SQLite persistence and historical query helpers."""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

LOGGER = logging.getLogger(__name__)
DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "weather.db"


def get_connection(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection, creating its parent directory when needed."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path, timeout=10)


def initialize_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the observations table and its duplicate-prevention constraint."""
    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS weather_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                temperature_c REAL NOT NULL,
                humidity_pct REAL NOT NULL,
                wind_speed_kmh REAL NOT NULL,
                UNIQUE(city, observed_at)
            )
        """)
    LOGGER.info("Initialized SQLite database at %s", db_path)


def save_weather(frame: pd.DataFrame, db_path: str | Path = DEFAULT_DB_PATH) -> int:
    """Insert clean rows; repeated city/time observations are ignored."""
    initialize_database(db_path)
    if frame.empty:
        return 0
    rows = []
    for row in frame[["city", "observed_at", "temperature_c", "humidity_pct", "wind_speed_kmh"]].itertuples(index=False, name=None):
        city, observed_at, temperature, humidity, wind = row
        timestamp = pd.Timestamp(observed_at)
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")
        rows.append((str(city), timestamp.isoformat(), float(temperature), float(humidity), float(wind)))
    with get_connection(db_path) as connection:
        before = connection.total_changes
        connection.executemany("""
            INSERT OR IGNORE INTO weather_observations
            (city, observed_at, temperature_c, humidity_pct, wind_speed_kmh)
            VALUES (?, ?, ?, ?, ?)
        """, rows)
        inserted = connection.total_changes - before
    LOGGER.info("Inserted %d weather rows", inserted)
    return inserted


def load_weather(db_path: str | Path = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Load saved observations, newest first."""
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        return pd.read_sql_query(
            "SELECT city, observed_at, temperature_c, humidity_pct, wind_speed_kmh "
            "FROM weather_observations ORDER BY observed_at DESC, city",
            connection,
        )
