from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.database import get_db
from api.models import City, WeatherRecord
from api.schemas import CitySchema, WeatherRecordSchema, WeatherSummarySchema

weather_router = APIRouter(prefix="/weather", tags=["weather"])
cities_router = APIRouter(prefix="/cities", tags=["cities"])


def _find_city(db: Session, city_name: str) -> City:
    """Busca uma cidade por nome (case-insensitive) ou levanta 404."""
    city = db.execute(
        select(City).where(func.lower(City.name) == city_name.strip().lower())
    ).scalar_one_or_none()
    if city is None:
        raise HTTPException(status_code=404, detail=f"City '{city_name}' not found")
    return city


def _to_record(weather: WeatherRecord, city: City | None) -> WeatherRecordSchema:
    """Converte um registro de clima em schema, usando o nome vindo de cities."""
    record = WeatherRecordSchema.model_validate(weather)
    if city is not None:
        record.city_name = city.name
        if not record.country:
            record.country = city.country
    return record


@weather_router.get("/latest", response_model=WeatherRecordSchema)
def latest_weather(
    city: str = Query(..., description="Nome da cidade (case-insensitive)"),
    db: Session = Depends(get_db),
) -> WeatherRecordSchema:
    """Retorna o registro de clima mais recente da cidade via JOIN com cities."""
    result = db.execute(
        select(WeatherRecord, City)
        .join(City, WeatherRecord.city_id == City.id)
        .where(func.lower(City.name) == city.strip().lower())
        .order_by(WeatherRecord.observation_dt.desc())
        .limit(1)
    ).first()

    if result is None:
        _find_city(db, city)
        raise HTTPException(
            status_code=404, detail=f"No weather data for city '{city}'"
        )

    weather, city_row = result
    return _to_record(weather, city_row)


@weather_router.get("/history", response_model=list[WeatherRecordSchema])
def weather_history(
    city: str = Query(..., description="Nome da cidade (case-insensitive)"),
    start: datetime | None = Query(None, description="Inicio do periodo (ISO 8601)"),
    end: datetime | None = Query(None, description="Fim do periodo (ISO 8601)"),
    db: Session = Depends(get_db),
) -> list[WeatherRecordSchema]:
    """Retorna o historico de registros da cidade, filtrado por periodo."""
    city_row = _find_city(db, city)

    stmt = (
        select(WeatherRecord, City)
        .join(City, WeatherRecord.city_id == City.id)
        .where(WeatherRecord.city_id == city_row.id)
    )
    if start is not None:
        stmt = stmt.where(WeatherRecord.observation_dt >= start)
    if end is not None:
        stmt = stmt.where(WeatherRecord.observation_dt <= end)
    stmt = stmt.order_by(WeatherRecord.observation_dt.asc())

    rows = db.execute(stmt).all()
    return [_to_record(weather, city) for weather, city in rows]


@weather_router.get("/summary", response_model=WeatherSummarySchema)
def weather_summary(
    city: str = Query(..., description="Nome da cidade (case-insensitive)"),
    db: Session = Depends(get_db),
) -> WeatherSummarySchema:
    """Retorna agregacoes simples de temperatura para a cidade."""
    city_row = _find_city(db, city)

    count, avg_temp, min_temp, max_temp = db.execute(
        select(
            func.count(WeatherRecord.id),
            func.avg(WeatherRecord.temperature),
            func.min(WeatherRecord.temperature),
            func.max(WeatherRecord.temperature),
        ).where(WeatherRecord.city_id == city_row.id)
    ).one()

    return WeatherSummarySchema(
        city_name=city_row.name,
        country=city_row.country,
        record_count=count or 0,
        avg_temperature=_to_float(avg_temp),
        min_temperature=_to_float(min_temp),
        max_temperature=_to_float(max_temp),
    )


@cities_router.get("", response_model=list[CitySchema])
def list_cities(db: Session = Depends(get_db)) -> list[CitySchema]:
    """Lista todas as cidades cadastradas."""
    cities = db.execute(select(City).order_by(City.name)).scalars().all()
    return [CitySchema.model_validate(city) for city in cities]


def _to_float(value: object) -> float | None:
    """Converte valores numericos (ex: Decimal) para float, preservando None."""
    return float(value) if value is not None else None