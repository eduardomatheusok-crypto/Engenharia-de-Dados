from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base, get_db
from api.main import app
from api.models import City, WeatherRecord


@pytest.fixture()
def db_engine():
    """Engine SQLAlchemy com banco SQLite em memoria (compartilhado entre sessoes)."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture()
def db_session(db_engine):
    """Sessao ligada ao banco de teste para semear dados."""
    session_factory = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)
    with session_factory() as session:
        yield session


@pytest.fixture()
def client(db_engine):
    """TestClient do FastAPI com a dependency get_db apontando para o banco de teste."""
    session_factory = sessionmaker(bind=db_engine, autoflush=False, autocommit=False)

    def override_get_db():
        db: Session = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def seed_data(db_session):
    """Popula uma cidade com dois registros de clima."""
    city = City(id=3448439, name="São Paulo", country="BR", timezone=-10800)
    db_session.add(city)
    db_session.add_all(
        [
            WeatherRecord(
                id=1,
                city_id=3448439,
                city_name="São Paulo",
                observation_dt=datetime(2026, 8, 26, 12, 0),
                temperature=23.16,
                humidity=64,
            ),
            WeatherRecord(
                id=2,
                city_id=3448439,
                city_name="São Paulo",
                observation_dt=datetime(2026, 8, 27, 12, 0),
                temperature=25.5,
                humidity=60,
            ),
        ]
    )
    db_session.commit()