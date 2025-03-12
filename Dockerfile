# Use official Python image
FROM python:3.11

RUN apt-get update && apt-get install -y postgresql-client libreoffice libreoffice-writer

# Set environment variables for LibreOffice
ENV HOME=/tmp
ENV PATH="/usr/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy requirements file and install dependencies
COPY app/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app/ .

# Copy the setup script and make it executable
RUN chmod +x setup.sh

# Use the setup script as the container entrypoint
CMD ["/bin/sh", "/app/setup.sh"]
