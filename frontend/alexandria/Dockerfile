FROM node:20-slim

WORKDIR /app

# Install system dependencies needed for some native node modules
RUN apt-get update && apt-get install -y python3 make g++ && rm -rf /var/lib/apt/lists/*

# Enable Corepack and prepare yarn
RUN corepack enable && corepack prepare yarn@stable --activate

COPY package.json ./
RUN yarn install

COPY . .

# Expose Lynx dev port
EXPOSE 3000

# Run dev server
CMD ["yarn", "dev"]
