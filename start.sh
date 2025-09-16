#!/bin/bash
# Start script for Render deployment
echo "Starting Smart Tourist Safety API..."

# Install dependencies
pip install -r requirements.txt

# Start the application
uvicorn main:app --host 0.0.0.0 --port $PORT --workers 4
