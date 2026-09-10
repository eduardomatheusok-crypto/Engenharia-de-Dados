from __future__ import annotations

import logging

from sqlalchemy import text
from sqlalchemy.engine import Engine

from api.database import Base, get_engine
from src.config import load_environment

logger = logging.getLogger(__name__)

FK_NAME = "fk_sp_weather_city"


def add_serial_id_to_weather(engine: Engine) -> None:
    """Adiciona a primary key surrogata ``id`` a sp_weather, se ainda nao existir."""
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE public.sp_weather "
                "ADD COLUMN IF NOT EXISTS id BIGSERIAL PRIMARY KEY"
            )
        )
    logger.info("Primary key 'id' garantida em sp_weather")


def populate_cities(engine: Engine) -> None:
    """Popula a tabela cities a partir dos dados ja existentes em sp_weather."""
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO cities (id, name, country, timezone)
                SELECT DISTINCT city_id, city_name, country, timezone
                FROM public.sp_weather
                WHERE city_id IS NOT NULL
                ON CONFLICT (id) DO NOTHING
                """
            )
        )
        row_count = conn.execute(text("SELECT COUNT(*) FROM cities")).scalar_one()
    logger.info("Tabela cities populada com %s cidades", row_count)


def add_foreign_key(engine: Engine) -> None:
    """Adiciona a foreign key de sp_weather para cities, se ainda nao existir."""
    with engine.begin() as conn:
        conn.execute(
            text(
                f"""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_constraint WHERE conname = '{FK_NAME}'
                    ) THEN
                        ALTER TABLE public.sp_weather
                        ADD CONSTRAINT {FK_NAME}
                        FOREIGN KEY (city_id) REFERENCES public.cities (id);
                    END IF;
                END $$;
                """
            )
        )
    logger.info("Foreign key %s garantida", FK_NAME)


def run_migration() -> None:
    """Executa a migracao de forma idempotente, preservando dados existentes."""
    load_environment()
    engine = get_engine()

    logger.info("Criando tabelas faltantes")
    Base.metadata.create_all(bind=engine, checkfirst=True)

    add_serial_id_to_weather(engine)
    populate_cities(engine)
    add_foreign_key(engine)

    logger.info("Migracao concluida com sucesso")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    run_migration()