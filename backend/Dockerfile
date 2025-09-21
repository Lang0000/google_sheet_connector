# Stage 1: Build stage with build dependencies
# This stage is used to install Python dependencies in a clean environment.
FROM python:3.11-slim as builder

# Set the working directory
WORKDIR /install

# Copy only the requirements file to leverage Docker cache
COPY requirements.txt .

# Install dependencies using pip
# Using a virtual environment is a good practice even inside a container
RUN python -m venv /venv && \
    /venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: Final stage for the application
# This stage creates the final, lean image for the application.
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the virtual environment with installed dependencies from the builder stage
COPY --from=builder /venv /venv

# Copy the application source code
# This includes everything inside the 'app' directory.
COPY ./app ./app

# Set the PATH environment variable to use the virtual environment's Python interpreter
ENV PATH="/venv/bin:$PATH"

# Expose port 8000 to allow external connections
EXPOSE 8000

# Command to run the application using uvicorn
# The app is located in app/main.py, and the FastAPI instance is named 'app'.
# --host 0.0.0.0 makes the server accessible from outside the container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
