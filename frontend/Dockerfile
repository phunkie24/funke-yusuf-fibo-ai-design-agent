# Frontend Dockerfile - Development Version
FROM node:18-alpine

WORKDIR /app

# Install dependencies
COPY package.json ./
RUN npm install --legacy-peer-deps

# Copy application files
COPY . .

# Expose port
EXPOSE 3000

# Set environment variables
ENV NEXT_TELEMETRY_DISABLED 1
ENV PORT 3000

# Run in development mode
CMD ["npm", "run", "dev"]
