FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY templates/ templates/
COPY static/ static/

# Create volume mount point for persistent data
VOLUME /app/data

# Expose port 8080
EXPOSE 8080

# Run the application
CMD ["python", "app.py"]
