# WeatherPipe-API

Pipeline ETL de dados de clima (OpenWeather -> PostgreSQL) com uma camada de API REST (FastAPI) para consulta dos dados carregados.

## Visao geral

O projeto tem dois componentes:

1. **Pipeline ETL** (`main.py` + `src/`)
   - Busca dados de clima para a cidade configurada na OpenWeather.
   - Salva o payload bruto em `data/weather_data.json`.
   - Normaliza os campos do JSON em um `DataFrame` com `pandas`.
   - Converte timestamps Unix para `America/Sao_Paulo`.
   - Carrega os dados em uma tabela PostgreSQL (`public.sp_weather`).

2. **API REST** (`api/`)
   - Expõe os dados carregados em PostgreSQL atraves de endpoints FastAPI.
   - Consulta `sp_weather` em JOIN com a tabela `cities`.
   - Reaproveita a mesma conexao e configuracao do pipeline.

## Arquitetura

```text
OpenWeather ──▶ data/weather_data.json ──▶ pandas ──▶ PostgreSQL
                                                    │  (sp_weather + cities)
                                                    ▼
                                       API REST (FastAPI) <── uvicorn :8000
```

## Estrutura do projeto

```text
WeatherPipe-API/
├── main.py                 # orquestra o pipeline (extract -> transform -> load)
├── src/
│   ├── config.py           # paths e variaveis de ambiente (.env)
│   ├── extract_data.py     # chamada a OpenWeather e JSON bruto
│   ├── transform_data.py   # normalizacao dos dados com pandas
│   └── load_data.py        # carga no PostgreSQL via SQLAlchemy
├── api/
│   ├── main.py             # instancia do FastAPI e inclusao dos routers
│   ├── database.py         # engine e sessao do SQLAlchemy
│   ├── models.py           # modelos City e WeatherRecord (sp_weather)
│   ├── schemas.py          # schemas Pydantic das respostas
│   ├── routes/weather.py   # endpoints da API
│   ├── migration.py        # cria tabela cities e a foreign key
│   └── Dockerfile          # imagem da API (uvicorn)
├── tests/                  # testes pytest dos endpoints
├── data/weather_data.json  # exemplo de dado bruto
├── docker-compose.yml      # services: db, app e api
├── Dockerfile              # imagem do pipeline
├── pyproject.toml          # dependencias (uv)
└── config/.env             # credenciais (nao versionado)
```

## Configuracao (.env)

Crie o arquivo `config/.env` com:

```env
OPENWEATHER_API_KEY=your_openweather_api_key
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=your_database_name
DB_HOST=your_database_host
DB_PORT=your_database_port
```

## Pipeline ETL

### Sem Docker

Rode o pipeline:

```bash
uv run --frozen python main.py --skip-extract
```

Use `--skip-extract` para trabalhar com o JSON local.
Remova essa opcao se quiser consultar a API em tempo real.

### Com Docker

Suba os containers:

```bash
docker compose up --build
```

O `docker-compose.yml` sobe:
- `db`: PostgreSQL
- `app`: pipeline Python

Veja os logs:

```bash
docker compose logs app
```

### Verificando os dados no banco

```bash
docker exec -it eng_dados_db psql -U eduardo -d engenharia_dados
```

```sql
SELECT COUNT(*) FROM public.sp_weather;
SELECT * FROM public.sp_weather LIMIT 5;
```

## API REST

A API expoe os dados de `sp_weather` via quatro endpoints:

| Metodo | Rota | Parametros | Descricao |
|---|---|---|---|
| `GET` | `/weather/latest` | `city` (obrigatorio) | Registro mais recente de clima da cidade |
| `GET` | `/weather/history` | `city`, `start`, `end` | Historico no periodo (ISO 8601) |
| `GET` | `/weather/summary` | `city` | Media, minima e maxima de temperatura |
| `GET` | `/cities` | — | Lista as cidades cadastradas |

Exemplos:

```bash
curl "http://localhost:8000/weather/latest?city=Sao%20Paulo"
curl "http://localhost:8000/weather/history?city=Sao%20Paulo&start=2026-08-01T00:00:00&end=2026-08-31T23:59:59"
curl "http://localhost:8000/weather/summary?city=Sao%20Paulo"
curl "http://localhost:8000/cities"
```

Documentacao interativa em `http://localhost:8000/docs` (Swagger UI).

### Migracao da tabela cities

A tabela `sp_weather` ja grava o `city_id` da OpenWeather. Para a API
fazer o JOIN, a tabela `cities` (id, name, country, timezone) precisa
existir e estar populada. Rode a migracao uma unica vez:

```bash
uv run --frozen python -m api.migration
```

A migracao e idempotente e preserva os dados existentes. Ela:

1. Cria a tabela `cities` se nao existir.
2. Adiciona a primary key `id` em `sp_weather`, se ainda nao existir.
3. Popula `cities` a partir dos dados distintos ja presentes em `sp_weather`.
4. Adiciona a constraint `fk_sp_weather_city` ligando `sp_weather.city_id`
   a `cities.id`.

Para cadastrar uma cidade manualmente:

```sql
INSERT INTO public.cities (id, name, country, timezone) VALUES (3448439, 'São Paulo', 'BR', -10800);
```

> Nota: a migracao assume que `sp_weather` foi criada pela versao atual do
> pipeline (que inclui a coluna `city_id`). Se a tabela ja existir com
> outro esquema, recrie o schema com `docker compose down -v` e rode o
> pipeline novamente antes de migrar.

### Rodando a API sem Docker

```bash
uv run --frozen python -m api.migration

# desenvolvimento (reload automatico)
uv run --frozen uvicorn api.main:app --reload --port 8000

# producao
uv run --frozen uvicorn api.main:app --host 0.0.0.0 --port 8000
```

Preencha `DB_HOST=localhost` no `config/.env` para apontar para o banco local.

### Rodando a API com Docker

O `docker-compose.yml` sobe o servico `api` (porta 8000), alem do banco
e do pipeline:

```bash
docker compose up --build
```

A API fica disponivel em `http://localhost:8000`.

Veja os logs:

```bash
docker compose logs api
```

### Parando a stack

```bash
docker compose down
```

Para apagar tambem os dados do PostgreSQL (volume persistente):

```bash
docker compose down -v
```

## Testes

```bash
uv run --frozen pytest -v
```

Os testes usam um banco SQLite em memoria (sem precisar de Docker) e
cobrem `GET /weather/latest`, `/weather/history`, `/weather/summary` e
`GET /cities`.

## Tecnologias

- **Extract**: `requests` para consultar a OpenWeather.
- **Transform**: `pandas` para normalizar o JSON, renomear colunas e converter datas.
- **Load**: `SQLAlchemy` + `psycopg2` com modelagem explicita da tabela antes da insercao.
- **API**: `FastAPI` + `uvicorn` + `Pydantic`.
- **Testes**: `pytest` com SQLite em memoria.
- **Docker**: imagem Python com `uv`, PostgreSQL persistido em volume.
- **Configuracao**: `src/config.py` concentra leitura do `.env`, caminhos e URL do banco.

## Resultado esperado

Depois da execucao do pipeline, a tabela `public.sp_weather` existe no banco
`engenharia_dados`, com campos como:

- cidade
- temperatura
- sensacao termica
- pressao
- umidade
- vento
- nuvens
- nascer e por do sol
- descricao do tempo

E a API (roda via `uvicorn` ou Docker) devolve esses dados pelos endpoints
listados acima.

## Melhorias futuras

- Adicionar testes automatizados para a transformacao.
- Incluir historico de execucoes.
- Persistir metadados de ingestao, como data de carga e origem.