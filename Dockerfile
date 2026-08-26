FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
COPY src ./src
COPY main.py ./
COPY data ./data

RUN uv sync --frozen --no-dev

CMD ["uv", "run", "--frozen", "python", "main.py"]
