# Dockerfile for RealtimeSTT service
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    portaudio19-dev \
    python3-dev \
    gcc \
    g++ \
    make \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install RealtimeSTT
RUN pip install --no-cache-dir RealtimeSTT

# Install additional dependencies for web service
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    websockets \
    python-multipart

# Copy service files
COPY voice_service.py .
COPY requirements.txt .

# Install any additional requirements
RUN pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 8000

# Run the service
CMD ["python", "voice_service.py"]