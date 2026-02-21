FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (including ODBC driver for Azure SQL)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg2 \
    unixodbc-dev \
    && curl https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > /tmp/microsoft.gpg \
    && install -o root -g root -m 644 /tmp/microsoft.gpg /usr/share/keyrings/microsoft-prod.gpg \
    && sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/usr/share/keyrings/microsoft-prod.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" > /etc/apt/sources.list.d/mssql-release.list' \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18 \
    && rm -rf /var/lib/apt/lists/* /tmp/microsoft.gpg

# Copy shared package
COPY shared/ /app/shared/

# Copy dictation service
COPY services/dictation/pyproject.toml /app/services/dictation/
COPY services/dictation/app/ /app/services/dictation/app/

# Install dependencies
RUN pip install --no-cache-dir \
    fastapi[standard] \
    uvicorn[standard] \
    python-multipart \
    openai \
    azure-identity \
    sqlalchemy \
    aioodbc \
    langfuse \
    structlog \
    pyyaml

# Config is mounted via docker-compose volumes
ENV PYTHONPATH=/app
EXPOSE 8010

CMD ["uvicorn", "services.dictation.app.main:app", "--host", "0.0.0.0", "--port", "8010", "--workers", "2"]
