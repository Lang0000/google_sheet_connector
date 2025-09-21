# Stage 1: Build the React application
# This stage uses a Node.js environment to install dependencies and create a production build.
FROM node:18-alpine AS build

# Set the working directory
WORKDIR /app

# Copy package management files to leverage Docker cache
COPY package.json package-lock.json ./

# Install project dependencies
RUN npm install

# Copy the rest of the frontend source code
COPY . .

# Build the application for production
# The output will be in the /app/build directory.
RUN npm run build

# Stage 2: Serve the static files using Nginx
# This stage creates the final, lightweight image using a production-ready web server.
FROM nginx:1.25-alpine AS serve

# Copy the built static files from the 'build' stage
COPY --from=build /app/build /usr/share/nginx/html

# Copy the custom Nginx configuration file
# This is crucial for handling API proxying and client-side routing.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80, which is the default port for Nginx
EXPOSE 80

# Command to start the Nginx server in the foreground
CMD ["nginx", "-g", "daemon off;"]

