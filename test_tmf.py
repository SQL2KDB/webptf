#!/usr/bin/env python3
"""
Test script to verify TMF data download works correctly.
Run this to diagnose Yahoo Finance API issues.
"""

import sys
import os

def test_with_system_python():
    """Test using system Python (may have yfinance 0.2.38)"""
    print("=== Testing with system Python ===")
    try:
        import yfinance as yf
        print(f"yfinance version: {yf.__version__}")

        from datetime import datetime, timedelta
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

        print(f"Downloading TMF data from {start_date.date()} to {end_date.date()}...")
        data = yf.download('TMF', start=start_date, end=end_date, progress=False)

        if data.empty:
            print("ERROR: Empty data returned by yfinance 0.2.38")
            print("This version has known issues with Yahoo Finance API")
            return False
        else:
            print(f"SUCCESS: Got {len(data)} rows of data")
            print(f"Data shape: {data.shape}")
            return True

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        return False

def test_with_venv():
    """Test using virtual environment (has yfinance 1.2.0)"""
    print("\n=== Testing with virtual environment ===")

    # Check if venv exists
    if not os.path.exists("venv"):
        print("ERROR: Virtual environment not found at 'venv/'")
        print("Create it with: python3 -m venv venv")
        return False

    # Get path to venv Python
    if sys.platform == "win32":
        python_path = "venv\\Scripts\\python"
    else:
        python_path = "venv/bin/python"

    if not os.path.exists(python_path):
        print(f"ERROR: Python not found at {python_path}")
        return False

    # Run test in subprocess to ensure correct environment
    import subprocess
    test_code = '''
import yfinance as yf
from datetime import datetime, timedelta
print(f"yfinance version: {yf.__version__}")
end_date = datetime.now()
start_date = end_date - timedelta(days=30)
print(f"Downloading TMF data from {start_date.date()} to {end_date.date()}...")
data = yf.download('TMF', start=start_date, end=end_date, progress=False)
if data.empty:
    print("ERROR: Empty data returned")
    print("Data shape:", data.shape)
    exit(1)
else:
    print(f"SUCCESS: Got {len(data)} rows of data")
    print(f"Data shape: {data.shape}")
    exit(0)
'''

    try:
        result = subprocess.run([python_path, "-c", test_code],
                              capture_output=True, text=True, timeout=30)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("ERROR: Test timed out")
        return False
    except Exception as e:
        print(f"ERROR running test: {e}")
        return False

def main():
    print("TMF Data Download Test")
    print("=" * 40)

    system_ok = test_with_system_python()
    venv_ok = test_with_venv()

    print("\n" + "=" * 40)
    print("SUMMARY:")

    if not system_ok and venv_ok:
        print("✓ Virtual environment works correctly")
        print("✗ System Python has issues (outdated yfinance)")
        print("\nSOLUTION: Always run the app with virtual environment:")
        print("  source venv/bin/activate  # Linux/Mac")
        print("  venv\\Scripts\\activate    # Windows")
        print("  python src/app.py")
        print("\nOr use the provided run script:")
        print("  chmod +x run.sh")
        print("  ./run.sh")

    elif system_ok and venv_ok:
        print("✓ Both environments work")
        print("\nBut recommended to use virtual environment for consistency")

    elif not venv_ok:
        print("✗ Virtual environment has issues")
        print("\nTry recreating the virtual environment:")
        print("  rm -rf venv")
        print("  python3 -m venv venv")
        print("  source venv/bin/activate")
        print("  pip install -r requirements.txt")

    else:
        print("Unexpected state")

if __name__ == "__main__":
    main()