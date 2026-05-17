# Backend Dockerfile
# Uses Python 3.11 slim image (smaller than full image)

FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Install system dependencies needed by psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (Docker caches this layer)
# So if requirements don't change, pip install is skipped on rebuild
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Copy .env.example as .env (Docker Compose overrides these via environment)
COPY .env.example .env

# Expose port 8000
EXPOSE 8000

# Start the server
# --host 0.0.0.0 means "listen on all network interfaces" (required in Docker)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
