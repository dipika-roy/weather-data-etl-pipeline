"""Orchestrate one extract, transform, and load run."""
import logging

from .database import DEFAULT_DB_PATH, save_weather
from .extractor import fetch_current_weather
from .transform import transform_weather

LOGGER = logging.getLogger(__name__)


def run_pipeline(db_path=DEFAULT_DB_PATH) -> tuple[int, int]:
    """Fetch live weather, clean it, and save it. Return (cleaned, inserted)."""
    raw = fetch_current_weather()
    clean = transform_weather(raw)
    inserted = save_weather(clean, db_path)
    LOGGER.info("Pipeline complete: %d clean, %d inserted", len(clean), inserted)
    return len(clean), inserted
