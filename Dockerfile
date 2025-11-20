# Use a Python base image
FROM python:3.10-slim

# Install system dependencies needed for MoviePy (like ffmpeg)
RUN apt-get update -y && apt-get install -y ffmpeg

# Set the working directory inside the container
WORKDIR /app

# Copy requirements file and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY main.py .

# Expose the port that Uvicorn will listen on
EXPOSE 8080

# Define the command to start the application (Uvicorn)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]