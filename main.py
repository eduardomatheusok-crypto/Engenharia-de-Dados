from __future__ import annotations

import argparse
import logging
from pathlib import Path
from urllib.parse import quote_plus

from src.config import RAW_DATA_PATH, get_openweather_api_key, load_environment
from src.extract_data import extract_weather_data
from src.load_data import load_weather_data
from src.transform_data import data_transformations


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


def build_openweather_url(city: str, api_key: str) -> str:
    return (
        "https://api.openweathermap.org/data/2.5/weather"
        f"?q={quote_plus(city)}&units=metric&appid={api_key}"
    )


def pipeline(
    city: str = "Sao Paulo,BR",
    table_name: str = "sp_weather",
    raw_data_path: Path = RAW_DATA_PATH,
    skip_extract: bool = False,
) -> None:
    load_environment()

    try:
        logging.info("STEP 1: EXTRACT")
        if not skip_extract:
            try:
                api_key = get_openweather_api_key()
                url = build_openweather_url(city, api_key)
                extract_weather_data(url, raw_data_path)
            except Exception as exc:
                if raw_data_path.exists():
                    logging.warning(
                        "Extract failed, using existing local file instead: %s", exc
                    )
                else:
                    raise

        logging.info("STEP 2: TRANSFORM")
        df = data_transformations(raw_data_path)

        logging.info("STEP 3: LOAD")
        load_weather_data(table_name, df)

        print("\n" + "=" * 60)
        print("Pipeline completed successfully.")
        print("=" * 60)
    except Exception as exc:
        logging.exception("Pipeline failed: %s", exc)
        raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Weather ETL pipeline")
    parser.add_argument(
        "--city",
        default="Sao Paulo,BR",
        help="City name and country code used by OpenWeather",
    )
    parser.add_argument(
        "--table-name",
        default="sp_weather",
        help="Target PostgreSQL table name",
    )
    parser.add_argument(
        "--raw-data-path",
        default=str(RAW_DATA_PATH),
        help="Local path for the raw JSON file",
    )
    parser.add_argument(
        "--skip-extract",
        action="store_true",
        help="Use the local raw JSON file without calling the API",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pipeline(
        city=args.city,
        table_name=args.table_name,
        raw_data_path=Path(args.raw_data_path),
        skip_extract=args.skip_extract,
    )


if __name__ == "__main__":
    main()
