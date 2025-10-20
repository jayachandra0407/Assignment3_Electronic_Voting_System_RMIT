FROM python:3.11-slim

WORKDIR /app

# Install netcat for any future use
RUN apt-get update && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . . 

# Create ssl directory and generate self-signed certificates if not present
RUN mkdir -p /app/ssl && \
    if [ ! -f "/app/ssl/cert.pem" ]; then \
        apt-get update && apt-get install -y openssl && \
        openssl req -x509 -newkey rsa:2048 -nodes \
            -keyout /app/ssl/key.pem \
            -out /app/ssl/cert.pem \
            -days 365 \
            -subj "/C=AU/ST=Victoria/L=Melbourne/O=RMIT/CN=localhost" && \
        echo "✅ Self-signed SSL certificates generated"; \
    else \
        echo "✅ Using existing SSL certificates"; \
    fi

# # Copy specific SSL files instead of the entire directory
# COPY ssl/ /app/ssl/

# SET PYTHONPATH so Python can find modules in the root directory
ENV PYTHONPATH=/app

EXPOSE 8080 8443

# Direct startup without wait script - database connection will retry automatically
CMD ["python", "ssl_server.py"]