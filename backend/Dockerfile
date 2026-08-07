# Base Python image
FROM python:3.11-slim

# Prevent Python buffering
ENV PYTHONUNBUFFERED=1

# setting the working dir
WORKDIR /app

#install required Linux packages
RUN apt-get update && apt-get install -y \
    gcc \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

#install dependencies
COPY requirements.txt .

#install Python packages 
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app ./app

#copy model
COPY model ./model

#copy envronment example file
COPY .env.example .env

# Open Fast API port 
EXPOSE 8000

# Start the FastAPI server
#CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
#CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]