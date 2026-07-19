import requests
import requests
import json
from pathlib import Path

import logging

logging.basicConfig(level=logging.INFO)




def extract_weather_data(url:str) -> list:
    response = requests.get(url)
    data = response.son()

    if response.status_code != 200:
        logging.error("Erro na requisição")
        return []

    if not data:
        logging.error("Nenhum dado retornado")
        return []

    output_path = 'data/weather_data.json'
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(data,f, indent=4)

        logging.info("Arquivo salvo em {output_path}")
        return data