from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd

from src.config import RAW_DATA_PATH


logger = logging.getLogger(__name__)

BASE_COLUMNS = [
    "observation_dt",
    "city_id",
    "city_name",
    "code",
    "longitude",
    "latitude",
    "base",
    "visibility",
    "timezone",
    "temperature",
    "feels_like",
    "temp_min",
    "temp_max",
    "pressure",
    "humidity",
    "sea_level",
    "grnd_level",
    "wind_speed",
    "wind_deg",
    "wind_gust",
    "clouds",
    "system_type",
    "system_id",
    "country",
    "sunrise",
    "sunset",
    "weather_id",
    "weather_main",
    "weather_description",
    "weather_icon",
]

RENAME_MAP = {
    "dt": "observation_dt",
    "id": "city_id",
    "name": "city_name",
    "cod": "code",
    "coord.lon": "longitude",
    "coord.lat": "latitude",
    "main.temp": "temperature",
    "main.feels_like": "feels_like",
    "main.temp_min": "temp_min",
    "main.temp_max": "temp_max",
    "main.pressure": "pressure",
    "main.humidity": "humidity",
    "main.sea_level": "sea_level",
    "main.grnd_level": "grnd_level",
    "wind.speed": "wind_speed",
    "wind.deg": "wind_deg",
    "wind.gust": "wind_gust",
    "clouds.all": "clouds",
    "sys.type": "system_type",
    "sys.id": "system_id",
    "sys.country": "country",
    "sys.sunrise": "sunrise",
    "sys.sunset": "sunset",
}


def create_dataframe(path_name: Path = RAW_DATA_PATH) -> pd.DataFrame:
    if not path_name.exists():
        raise FileNotFoundError(f"Raw file not found: {path_name}")

    with path_name.open(encoding="utf-8") as handle:
        data = json.load(handle)

    df = pd.json_normalize(data)
    logger.info("Dataframe created successfully with %s columns", len(df.columns))
    return df


def normalize_weather_columns(df: pd.DataFrame) -> pd.DataFrame:
    if "weather" not in df.columns:
        logger.warning("Weather column not found, skipping weather normalization")
        return df

    weather_payload = [
        value[0] if isinstance(value, list) and value else {}
        for value in df["weather"].tolist()
    ]
    weather_df = pd.json_normalize(weather_payload).rename(
        columns={
            "id": "weather_id",
            "main": "weather_main",
            "description": "weather_description",
            "icon": "weather_icon",
        }
    )
    weather_df.index = df.index

    df = pd.concat([df.drop(columns=["weather"]), weather_df], axis=1)
    logger.info("Weather column normalized")
    return df


def rename_columns(df: pd.DataFrame, columns_names: dict[str, str]) -> pd.DataFrame:
    columns_to_rename = {
        source: target for source, target in columns_names.items() if source in df.columns
    }
    if columns_to_rename:
        logger.info("Renaming columns: %s", columns_to_rename)
        df = df.rename(columns=columns_to_rename)
    return df


def normalize_datetime_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
    for name in columns_names:
        if name in df.columns:
            converted = pd.Series(
                pd.to_datetime(df[name], unit="s", utc=True, errors="coerce"),
                index=df.index,
            )
            df[name] = converted.dt.tz_convert("America/Sao_Paulo")

    logger.info("Datetime columns normalized")
    return df


def drop_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
    columns_to_drop = [column for column in columns_names if column in df.columns]
    if columns_to_drop:
        logger.info("Dropping columns: %s", columns_to_drop)
        df = df.drop(columns=columns_to_drop)
    return df


def select_and_order_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
    available_columns = [column for column in columns_names if column in df.columns]
    return df.loc[:, available_columns]


def data_transformations(path_name: Path = RAW_DATA_PATH) -> pd.DataFrame:
    logger.info("Starting transformations")
    df = create_dataframe(path_name)
    df = normalize_weather_columns(df)
    df = rename_columns(df, RENAME_MAP)
    df = normalize_datetime_columns(df, ["observation_dt", "sunrise", "sunset"])
    df = drop_columns(df, ["weather"])
    df = select_and_order_columns(df, BASE_COLUMNS)
    logger.info("Transformations completed")
    return df
