FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install all dependencies (including devDependencies for build)
RUN npm ci

# Copy application files
COPY . .

# Set build-time environment variable for Next.js
ARG FASTAPI_URL=http://ai-core:8000
ENV FASTAPI_URL=$FASTAPI_URL

# Build the Next.js application
RUN npm run build

EXPOSE 3000

# Start the production server
CMD ["npm", "start"]