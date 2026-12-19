FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home appuser

COPY requirements-dev.txt .

RUN pip install --no-cache-dir -r requirements-dev.txt

COPY pyproject.toml .
COPY src ./src

RUN pip install --no-cache-dir -e .

ENV PYTHONPATH=/app/src

USER appuser

EXPOSE 8000

CMD ["uvicorn", "tracking_api.main:app", "--host", "0.0.0.0", "--port", "8000"]