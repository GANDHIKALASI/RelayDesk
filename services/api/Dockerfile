FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip

COPY services/api/pyproject.toml /app/services/api/pyproject.toml
RUN pip install --no-cache-dir /app/services/api

COPY services/api/app /app/app
COPY migrations /app/migrations

ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

