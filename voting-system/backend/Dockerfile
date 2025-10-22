# FROM python:3.11-slim

# WORKDIR /app

# # Install netcat for wait-for-db script
# RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .

# # Make wait script executable
# RUN chmod +x wait-for-db.sh

# EXPOSE 8080

# # CMD ["./wait-for-db.sh", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--reload"]

# CMD ["./wait-for-db.sh", "python", "ssl_server.py"]

FROM python:3.11-slim

WORKDIR /app

# Install netcat for any future use
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080 8443

# Direct startup without wait script - database connection will retry automatically
CMD ["python", "ssl_server.py"]