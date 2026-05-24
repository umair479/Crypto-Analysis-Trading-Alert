#!/bin/bash

# Start Crypto Trading Bot Web Interface
# This script will start the Flask web application

echo ""
echo "======================================"
echo "   Crypto Trading Analysis Bot"
echo "======================================"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy .env.example to .env and configure your credentials."
    echo ""
    echo "Run this command:"
    echo "  cp .env.example .env"
    echo ""
    exit 1
fi

# Check if venv exists
if [ ! -d venv ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi

# Install/update dependencies
echo ""
echo "Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

# Start the application
echo ""
echo "✅ Starting Crypto Trading Bot..."
echo ""
echo "📊 Web Dashboard: http://127.0.0.1:5000"
echo "📈 Signals: http://127.0.0.1:5000/signals"
echo "📉 Analytics: http://127.0.0.1:5000/analytics"
echo ""
echo "Press Ctrl+C to stop the bot"
echo ""

python app.py
