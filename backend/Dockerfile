FROM python:3.9

WORKDIR /app

# Install netcat for waiting on database
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Use the startup script
# CMD ["python", "start_server.py"]