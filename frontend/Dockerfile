# Use a large Node.js base image to build the application and name it "build"
FROM node:24-alpine AS build

# Exact same steps as before
WORKDIR /app

COPY package.json package-lock.json /app/

RUN npm ci

COPY . /app

RUN npm run build

# Create a new Docker image and name it "prod"
FROM node:24-alpine AS prod

WORKDIR /app

# Copy the built application from the "build" image into the "prod" image
# This will only copy whatever is in the .output folder and ignore useless files like node_modules!
COPY --from=build /app/.output /app/.output

# Start is the same as before
CMD ["node", ".output/server/index.mjs"] 