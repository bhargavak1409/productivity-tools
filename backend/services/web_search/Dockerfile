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

# Copy web search service
COPY services/web_search/pyproject.toml /app/services/web_search/
COPY services/web_search/app/ /app/services/web_search/app/

# Install dependencies
RUN pip install --no-cache-dir \
    fastapi[standard] \
    uvicorn[standard] \
    httpx \
    sqlalchemy \
    aioodbc \
    langfuse \
    structlog \
    pyyaml \
    azure-identity

# Config is mounted via docker-compose volumes
ENV PYTHONPATH=/app
EXPOSE 8020

CMD ["uvicorn", "services.web_search.app.main:app", "--host", "0.0.0.0", "--port", "8020", "--workers", "2"]
