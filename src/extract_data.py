from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import requests

from src.config import RAW_DATA_PATH


logger = logging.getLogger(__name__)


def extract_weather_data(url: str, output_path: Path = RAW_DATA_PATH) -> dict[str, Any]:
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()
    if not isinstance(data, dict) or not data:
        raise ValueError("OpenWeather returned an empty or invalid payload.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info("Raw data saved to %s", output_path)
    return data
