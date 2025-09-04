FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Make start script executable
RUN chmod +x start.sh

# Set environment variables for build
ENV DEBUG=0
ENV SECRET_KEY=build-secret-key
ENV ALLOWED_HOSTS=localhost,127.0.0.1

# Create a temporary SQLite database for build
ENV DATABASE_URL=sqlite:///db.sqlite3

# Run migrations and collect static files (with error handling)
RUN python manage.py migrate --run-syncdb || echo "Migrations failed, continuing..."
RUN python manage.py collectstatic --noinput || echo "Static files collection failed, continuing..."

# Expose port
EXPOSE 8000

# Start command
CMD ["./start.sh"]
