from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.config import get_database_url


class Base(DeclarativeBase):
    """Base declarativa para os modelos da API."""


_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def get_engine() -> Engine:
    """Cria (ou reutiliza) o engine do SQLAlchemy a partir da config central do projeto."""
    global _engine
    if _engine is None:
        _engine = create_engine(get_database_url())
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Retorna uma factory de sessoes, criando o engine na primeira chamada."""
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(
            bind=get_engine(), autoflush=False, autocommit=False
        )
    return _session_factory


def get_db() -> Generator[Session, None, None]:
    """Dependency do FastAPI que fornece uma sessao por request."""
    session_factory = get_session_factory()
    db: Session = session_factory()
    try:
        yield db
    finally:
        db.close()