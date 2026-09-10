from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


class City(Base):
    """Catalogo de cidades conhecidas.

    O campo ``id`` usa o mesmo identificador da OpenWeather que ja e
    gravado em ``sp_weather.city_id`` pelo pipeline, permitindo a
    integracao via foreign key sem alterar a extracao.
    """

    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str | None] = mapped_column(String(10))
    timezone: Mapped[int | None] = mapped_column(Integer)

    weather_records: Mapped[list[WeatherRecord]] = relationship(
        back_populates="city"
    )


class WeatherRecord(Base):
    """Mapeia a tabela ``sp_weather`` criada pelo pipeline ETL."""

    __tablename__ = "sp_weather"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    observation_dt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    city_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("cities.id", name="fk_sp_weather_city")
    )
    city_name: Mapped[str | None] = mapped_column(String(100))
    code: Mapped[int | None] = mapped_column(Integer)
    longitude: Mapped[float | None] = mapped_column(Float)
    latitude: Mapped[float | None] = mapped_column(Float)
    base: Mapped[str | None] = mapped_column(String(50))
    visibility: Mapped[int | None] = mapped_column(Integer)
    timezone: Mapped[int | None] = mapped_column(Integer)
    temperature: Mapped[float | None] = mapped_column(Float)
    feels_like: Mapped[float | None] = mapped_column(Float)
    temp_min: Mapped[float | None] = mapped_column(Float)
    temp_max: Mapped[float | None] = mapped_column(Float)
    pressure: Mapped[int | None] = mapped_column(Integer)
    humidity: Mapped[int | None] = mapped_column(Integer)
    sea_level: Mapped[int | None] = mapped_column(Integer)
    grnd_level: Mapped[int | None] = mapped_column(Integer)
    wind_speed: Mapped[float | None] = mapped_column(Float)
    wind_deg: Mapped[int | None] = mapped_column(Integer)
    wind_gust: Mapped[float | None] = mapped_column(Float)
    clouds: Mapped[int | None] = mapped_column(Integer)
    system_type: Mapped[int | None] = mapped_column(Integer)
    system_id: Mapped[int | None] = mapped_column(Integer)
    country: Mapped[str | None] = mapped_column(String(10))
    sunrise: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sunset: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    weather_id: Mapped[int | None] = mapped_column(Integer)
    weather_main: Mapped[str | None] = mapped_column(String(50))
    weather_description: Mapped[str | None] = mapped_column(String(255))
    weather_icon: Mapped[str | None] = mapped_column(String(20))

    city: Mapped[City | None] = relationship(back_populates="weather_records")