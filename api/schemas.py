from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CitySchema(BaseModel):
    """Schema de saida para uma cidade."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    country: str | None = None
    timezone: int | None = None


class WeatherRecordSchema(BaseModel):
    """Schema de saida para um registro de clima (join sp_weather + cities)."""

    model_config = ConfigDict(from_attributes=True)

    observation_dt: datetime
    city_id: int | None = None
    city_name: str | None = None
    code: int | None = None
    longitude: float | None = None
    latitude: float | None = None
    base: str | None = None
    visibility: int | None = None
    timezone: int | None = None
    temperature: float | None = None
    feels_like: float | None = None
    temp_min: float | None = None
    temp_max: float | None = None
    pressure: int | None = None
    humidity: int | None = None
    sea_level: int | None = None
    grnd_level: int | None = None
    wind_speed: float | None = None
    wind_deg: int | None = None
    wind_gust: float | None = None
    clouds: int | None = None
    system_type: int | None = None
    system_id: int | None = None
    country: str | None = None
    sunrise: datetime | None = None
    sunset: datetime | None = None
    weather_id: int | None = None
    weather_main: str | None = None
    weather_description: str | None = None
    weather_icon: str | None = None


class WeatherSummarySchema(BaseModel):
    """Schema de saida com agregacoes simples por cidade."""

    city_name: str
    country: str | None = None
    record_count: int
    avg_temperature: float | None = None
    min_temperature: float | None = None
    max_temperature: float | None = None