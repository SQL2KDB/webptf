#!/bin/bash
# Script to test project0 with TMF scenario

echo "=========================================="
echo "PROJECT0 TMF TEST"
echo "=========================================="
echo "Test: \$100 invested in TMF on April 3, 2023"
echo "Expected ending value: ~\$58.40"
echo "=========================================="

# Activate virtual environment
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "ERROR: Virtual environment not found at venv/"
    echo "Create it with: python3 -m venv venv"
    echo "Then install dependencies: pip install -r requirements.txt"
    exit 1
fi

# Check if app.py exists
if [ ! -f "src/app.py" ]; then
    echo "ERROR: src/app.py not found"
    exit 1
fi

# Create test data file
cat > test_tmf_data.json << 'EOF'
{
    "portfolio": {
        "TMF": 100
    },
    "start_date": "2023-04-03",
    "end_date": "2024-04-03",
    "rebalance_freq": "none",
    "initial_investment": 100
}
EOF

echo ""
echo "Test data created: test_tmf_data.json"
echo ""
echo "To run the test:"
echo "1. Open Terminal 1 and run:"
echo "   source venv/bin/activate && python src/app.py"
echo ""
echo "2. Open Terminal 2 and run:"
echo "   curl -X POST http://localhost:5000/analyze \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d @test_tmf_data.json"
echo ""
echo "3. Look for 'portfolio_values' in the response."
echo "   The last value should be close to \$58.40."
echo ""
echo "=========================================="
echo "EXPECTED RESULT:"
echo "  Starting value: \$100.00"
echo "  Ending value:   ~\$58.40"
echo "  Return:         ~-41.6%"
echo "=========================================="
echo ""
echo "Note: The 1-for-10 reverse split on Dec 4, 2023"
echo "      should be automatically handled by yfinance."
echo ""