from __future__ import annotations

import logging

import pandas as pd
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    func,
    select,
)

from src.config import get_database_url


logger = logging.getLogger(__name__)


def get_engine():
    return create_engine(get_database_url())


def build_weather_table(table_name: str) -> Table:
    metadata = MetaData(schema="public")
    return Table(
        table_name,
        metadata,
        Column("observation_dt", DateTime(timezone=True), nullable=False),
        Column("city_id", BigInteger),
        Column("city_name", String(100)),
        Column("code", Integer),
        Column("longitude", Float),
        Column("latitude", Float),
        Column("base", String(50)),
        Column("visibility", Integer),
        Column("timezone", Integer),
        Column("temperature", Float),
        Column("feels_like", Float),
        Column("temp_min", Float),
        Column("temp_max", Float),
        Column("pressure", Integer),
        Column("humidity", Integer),
        Column("sea_level", Integer),
        Column("grnd_level", Integer),
        Column("wind_speed", Float),
        Column("wind_deg", Integer),
        Column("wind_gust", Float),
        Column("clouds", Integer),
        Column("system_type", Integer),
        Column("system_id", Integer),
        Column("country", String(10)),
        Column("sunrise", DateTime(timezone=True)),
        Column("sunset", DateTime(timezone=True)),
        Column("weather_id", Integer),
        Column("weather_main", String(50)),
        Column("weather_description", String(255)),
        Column("weather_icon", String(20)),
    )


def create_weather_table(engine, table_name: str) -> Table:
    weather_table = build_weather_table(table_name)
    weather_table.create(bind=engine, checkfirst=True)
    return weather_table


def load_weather_data(table_name: str, df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("DataFrame is empty. Nothing to load.")

    engine = get_engine()
    try:
        weather_table = create_weather_table(engine, table_name)
        records = df.where(pd.notna(df), None).to_dict(orient="records")

        with engine.begin() as connection:
            connection.execute(weather_table.insert(), records)
            total_records = connection.execute(
                select(func.count()).select_from(weather_table)
            ).scalar_one()

        logger.info("Data loaded into table %s", table_name)
        logger.info("Total records in %s: %s", table_name, total_records)
    finally:
        engine.dispose()
