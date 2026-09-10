from __future__ import annotations

from fastapi import FastAPI

from api.routes import weather

app = FastAPI(
    title="WeatherPipe API",
    description=(
        "API REST para consultar os dados de clima carregados pelo pipeline "
        "ETL na tabela sp_weather."
    ),
    version="0.1.0",
)

app.include_router(weather.weather_router)
app.include_router(weather.cities_router)


@app.get("/", tags=["info"])
def root() -> dict[str, str]:
    """Endpoint raiz com informacoes basicas da API."""
    return {"app": "WeatherPipe API", "docs": "/docs"}


@app.get("/health", tags=["info"])
def health() -> dict[str, str]:
    """Endpoint de healthcheck da API."""
    return {"status": "ok"}