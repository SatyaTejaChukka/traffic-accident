# Stage 1: Build stage with full build tools
FROM python:3.9-slim as builder

# Set working directory
WORKDIR /app

# Install poetry for dependency management
# Using poetry is a bit overkill for this project, but it's a good practice
# For this project, we will stick to requirements.txt as per the spec

# Copy requirements file
COPY ./requirements.txt /app/requirements.txt

# Install dependencies
# We install them into a virtual environment to keep them isolated
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir -r requirements.txt

# ---

# Stage 2: Final production stage
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy the virtual environment from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy the application code
COPY ./app /app/app
COPY ./model /app/model

# Set the path to include the venv
ENV PATH="/opt/venv/bin:$PATH"

# Expose the port the app runs on
EXPOSE 8000

# Add a healthcheck
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD [ "python", "-c", "import requests; requests.get('http://localhost:8000/api/health')" ]

# Command to run the application
# Use gunicorn for production with uvicorn workers
# For simplicity in this example, we will use uvicorn directly
# For a real production environment, you would use:
# CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "app.main:app", "--bind", "0.0.0.0:8000"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
