FROM node:18-alpine

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

# EXPOSE 3000

EXPOSE 3002
# Change from 3000 to 3001


CMD ["npm", "start"]

# CMD ["node", "https_server.js"]