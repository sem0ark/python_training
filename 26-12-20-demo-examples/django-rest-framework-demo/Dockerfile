FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv \
    && uv sync --frozen --no-dev

COPY manage.py ./
COPY config ./config
COPY books ./books

EXPOSE 8000

CMD ["sh", "-c", "uv run python manage.py migrate && exec uv run python manage.py runserver 0.0.0.0:8000"]
