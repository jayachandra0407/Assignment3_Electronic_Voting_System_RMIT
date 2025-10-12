# Simple Node image
FROM node:18-slim

WORKDIR /app

# Copy only needed files
COPY server.js .
COPY pages ./pages

EXPOSE 3000

# Install express
RUN npm init -y && npm install express

CMD ["node", "server.js"]
