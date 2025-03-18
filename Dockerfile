# Use official Python slim image
FROM python:3.11-slim

# Install system dependencies and clean up apt caches
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libreoffice \
    libreoffice-writer \
 && rm -rf /var/lib/apt/lists/*

# Set environment variables for LibreOffice
ENV HOME=/tmp

# Set working directory
WORKDIR /app

# Copy requirements file and install dependencies
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files and make setup script executable
COPY app/ .
RUN chmod +x setup.sh

# Use the setup script as the container entrypoint
ENTRYPOINT ["/bin/sh", "/app/setup.sh"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
