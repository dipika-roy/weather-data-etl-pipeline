"""Clean and validate raw weather observations with Pandas."""
from __future__ import annotations

import logging
from typing import Any

import pandas as pd

LOGGER = logging.getLogger(__name__)
COLUMNS = ["city", "observed_at", "temperature_c", "humidity_pct", "wind_speed_kmh"]


def transform_weather(raw_records: list[dict[str, Any]]) -> pd.DataFrame:
    """Normalize records, discard unusable rows, and remove duplicates.

    Numeric blanks are filled only from another observation for the same city;
    rows still missing required measurements are dropped rather than fabricated.
    """
    if not raw_records:
        return pd.DataFrame(columns=COLUMNS)
    frame = pd.DataFrame(raw_records).reindex(columns=COLUMNS)
    frame["city"] = frame["city"].astype("string").str.strip()
    frame["observed_at"] = pd.to_datetime(frame["observed_at"], utc=True, errors="coerce")
    for column in ("temperature_c", "humidity_pct", "wind_speed_kmh"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=["city", "observed_at"])
    measurements = ["temperature_c", "humidity_pct", "wind_speed_kmh"]
    frame[measurements] = frame.groupby("city", sort=False)[measurements].transform(
        lambda values: values.ffill().bfill()
    )
    frame = frame.dropna(subset=measurements)
    frame = frame.drop_duplicates(subset=["city", "observed_at"], keep="last")
    frame = frame.sort_values(["observed_at", "city"]).reset_index(drop=True)
    LOGGER.info("Transformed %d raw rows into %d clean rows", len(raw_records), len(frame))
    return frame
