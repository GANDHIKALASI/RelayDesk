FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip

COPY services/worker/pyproject.toml /app/services/worker/pyproject.toml
RUN pip install --no-cache-dir /app/services/worker

COPY services/worker/worker /app/worker

ENV PYTHONPATH=/app

CMD ["python", "-m", "worker.main"]

