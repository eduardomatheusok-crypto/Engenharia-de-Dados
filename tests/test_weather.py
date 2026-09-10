from __future__ import annotations

import pytest


def test_list_cities(client, seed_data):
    """GET /cities retorna as cidades cadastradas."""
    response = client.get("/cities")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["name"] == "São Paulo"
    assert payload[0]["country"] == "BR"
    assert payload[0]["timezone"] == -10800


def test_latest_weather(client, seed_data):
    """GET /weather/latest retorna o registro mais recente com JOIN em cities."""
    response = client.get("/weather/latest", params={"city": "São Paulo"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["city_name"] == "São Paulo"
    assert payload["temperature"] == 25.5


def test_latest_weather_case_insensitive(client, seed_data):
    """GET /weather/latest funciona com nome em caixa diferente."""
    response = client.get("/weather/latest", params={"city": "são paulo"})
    assert response.status_code == 200
    assert response.json()["temperature"] == 25.5


def test_latest_weather_city_not_found(client):
    """GET /weather/latest retorna 404 para cidade inexistente."""
    response = client.get("/weather/latest", params={"city": "Cidade Inexistente"})
    assert response.status_code == 404


def test_history_with_period(client, seed_data):
    """GET /weather/history filtra o historico pelo periodo informado."""
    response = client.get(
        "/weather/history",
        params={
            "city": "São Paulo",
            "start": "2026-08-26T00:00:00",
            "end": "2026-08-26T23:59:59",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["temperature"] == 23.16


def test_history_return_all(client, seed_data):
    """GET /weather/history sem periodo retorna todos os registros."""
    response = client.get("/weather/history", params={"city": "São Paulo"})
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_summary(client, seed_data):
    """GET /weather/summary retorna agregacoes de temperatura."""
    response = client.get("/weather/summary", params={"city": "São Paulo"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["record_count"] == 2
    assert payload["avg_temperature"] == pytest.approx(24.33, abs=0.01)
    assert payload["min_temperature"] == pytest.approx(23.16)
    assert payload["max_temperature"] == pytest.approx(25.5)