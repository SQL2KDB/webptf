#!/bin/bash

# Run the Flask application with virtual environment

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    # Activate virtual environment
    source venv/bin/activate
fi

# Check Python and yfinance version
echo "Python version: $(python --version)"
echo "yfinance version: $(python -c "import yfinance; print(yfinance.__version__)")"

# Run Flask application
echo "Starting Flask application..."
echo "Server will be available at http://localhost:5001"
python src/app.py