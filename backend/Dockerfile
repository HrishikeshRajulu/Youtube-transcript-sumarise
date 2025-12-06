# Backend Dockerfile
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create working directory
WORKDIR /app/backend

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY *.py ./

# Create shared directories
RUN mkdir -p /app/shared/models /app/shared/work

# Expose port
EXPOSE 8000

# Run the API
CMD ["python", "api.py"]

