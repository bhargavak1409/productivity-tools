FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy shared package
COPY shared/ /app/shared/

# Copy gateway
COPY gateway/pyproject.toml /app/gateway/
COPY gateway/app/ /app/gateway/app/

# Install dependencies
RUN pip install --no-cache-dir \
    fastapi[standard] \
    uvicorn[standard] \
    httpx \
    slowapi \
    structlog \
    pyyaml \
    azure-identity \
    openai

# Config is mounted via docker-compose volumes
ENV PYTHONPATH=/app
EXPOSE 8000

CMD ["uvicorn", "gateway.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
