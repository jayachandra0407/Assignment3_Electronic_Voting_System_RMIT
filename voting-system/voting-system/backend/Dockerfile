# Use a lightweight Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install required system packages (MySQL client + network tools)
RUN apt-get update && \
    apt-get install -y default-mysql-client netcat-traditional && \
    rm -rf /var/lib/apt/lists/*

# Copy dependency list and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app source code
COPY app/ app/

# Copy the wait script
COPY wait-for-db.sh /wait-for-db.sh
RUN chmod +x /wait-for-db.sh

# Expose FastAPI port (optional but good practice)
EXPOSE 8000

# Run wait script, then start FastAPI
CMD ["/wait-for-db.sh", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
