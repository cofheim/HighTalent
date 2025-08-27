FROM python:3.11-slim

WORKDIR /app

# Install postgresql-client for the entrypoint script
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-client && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Copy and make the entrypoint script executable
COPY docker-entrypoint.sh .
RUN chmod +x docker-entrypoint.sh

# Run the entrypoint script
ENTRYPOINT ["./docker-entrypoint.sh"]
