# Eng Dados

Projeto de engenharia de dados para coletar dados de clima da OpenWeather, tratar o JSON bruto e carregar o resultado em PostgreSQL.

## O que a aplicacao faz

1. Busca dados de clima para a cidade configurada.
2. Salva o payload bruto em `data/weather_data.json`.
3. Normaliza os campos do JSON em um `DataFrame`.
4. Converte timestamps Unix para `America/Sao_Paulo`.
5. Carrega os dados em uma tabela PostgreSQL.

## Estrutura do projeto

- `main.py`: orquestra o pipeline.
- `src/extract_data.py`: faz a chamada para a API e salva o JSON bruto.
- `src/transform_data.py`: normaliza e organiza os dados.
- `src/load_data.py`: carrega o resultado no PostgreSQL.
- `src/config.py`: centraliza paths e variaveis de ambiente.
- `data/weather_data.json`: exemplo de dado bruto.
- `docker-compose.yml`: sobe a aplicacao e o banco via Docker.
- `Dockerfile`: imagem da aplicacao Python.

## Como usar sem Docker

### 1. Configure o ambiente

Crie o arquivo `config/.env` com:

```env
OPENWEATHER_API_KEY=your_openweather_api_key
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=your_database_name
DB_HOST=your_database_host
DB_PORT=your_database_port
```

### 2. Rode o pipeline

```bash
uv run --frozen python main.py --skip-extract
```

Use `--skip-extract` para trabalhar com o JSON local.
Remova essa opcao se quiser consultar a API em tempo real.

### 3. Teste no banco

No `psql`:

```sql
SELECT COUNT(*) FROM public.sp_weather;
SELECT * FROM public.sp_weather LIMIT 5;
```

## Como usar com Docker

### 1. Suba os containers

```bash
docker compose up --build
```

O `docker-compose.yml` sobe:
- `db`: PostgreSQL
- `app`: pipeline Python

### 2. Veja os logs

```bash
docker compose logs app
```

### 3. Consulte o banco

```bash
docker exec -it eng_dados_db psql -U eduardo -d engenharia_dados
```

Depois rode:

```sql
SELECT COUNT(*) FROM public.sp_weather;
SELECT * FROM public.sp_weather LIMIT 5;
```

### 4. Parar a stack

```bash
docker compose down
```

## Resumo tecnico

O projeto segue um fluxo ETL simples:

- **Extract**: usa `requests` para consultar a OpenWeather.
- **Transform**: usa `pandas` para normalizar o JSON, renomear colunas e converter datas.
- **Load**: usa `SQLAlchemy` + `psycopg2` com uma modelagem explicita da tabela antes da insercao.

O arquivo `src/config.py` concentra:
- leitura do `.env`
- caminho do JSON bruto
- montagem da URL do banco

O Docker foi montado com:
- `Dockerfile` para empacotar a aplicacao
- `docker-compose.yml` para subir app e banco juntos
- volume persistente para manter os dados do PostgreSQL

Se voce quiser recriar a tabela com a modelagem nova do zero, rode:

```bash
docker compose down -v
docker compose up --build
```

## Resultado esperado

Depois da execucao, a tabela `public.sp_weather` deve existir no banco `engenharia_dados`, com campos como:

- cidade
- temperatura
- sensacao termica
- pressao
- umidade
- vento
- nuvens
- nascer e por do sol
- descricao do tempo

## Melhorias futuras

- Adicionar testes automatizados para a transformacao.
- Incluir historico de execucoes.
- Persistir metadados de ingestao, como data de carga e origem.
