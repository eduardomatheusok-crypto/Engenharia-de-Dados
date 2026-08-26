from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "weather_data.json"
DEFAULT_ENV_FILES = (
    PROJECT_ROOT / "config" / ".env",
    PROJECT_ROOT / ".env",
)


def load_environment() -> None:
    for env_file in DEFAULT_ENV_FILES:
        if env_file.exists():
            load_dotenv(env_file, override=False)


def get_openweather_api_key() -> str:
    value = os.getenv("OPENWEATHER_API_KEY") or os.getenv("api_key")
    if not value:
        raise EnvironmentError(
            "Missing OpenWeather API key. Set OPENWEATHER_API_KEY or api_key."
        )
    return value


def get_database_url() -> str:
    load_environment()

    user = os.getenv("DB_USER") or os.getenv("user")
    password = os.getenv("DB_PASSWORD") or os.getenv("password")
    database = os.getenv("DB_NAME") or os.getenv("database")
    host = os.getenv("DB_HOST", "host.docker.internal")
    port = os.getenv("DB_PORT", "5432")

    missing = [
        name
        for name, value in (
            ("DB_USER", user),
            ("DB_PASSWORD", password),
            ("DB_NAME", database),
        )
        if not value
    ]
    if missing:
        raise EnvironmentError("Missing database settings: " + ", ".join(missing))

    return (
        f"postgresql+psycopg2://{user}:{quote_plus(password)}"
        f"@{host}:{port}/{database}"
    )
