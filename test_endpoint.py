#!/usr/bin/env python3
"""
Test the /analyze endpoint with the fix for stocks that start trading during analysis period.
"""

import requests
import json
import sys

def test_analyze_endpoint():
    """Test the /analyze endpoint with different portfolio scenarios."""

    base_url = "http://localhost:5001"

    print("Testing /analyze endpoint with various scenarios")
    print("=" * 60)

    # Test 1: Single stock with no data (0100.HK alone)
    print("\n1. Testing 0100.HK alone (stock with limited data):")
    payload = {
        "portfolio": {"0100.HK": 100.0},
        "start_date": "2025-04-03",
        "end_date": "2026-04-03",
        "rebalance_freq": "none",
        "initial_investment": 10000
    }

    try:
        response = requests.post(f"{base_url}/analyze", json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"   Success! Status: {result.get('status', 'N/A')}")
            print(f"   Portfolio values length: {len(result.get('values', []))}")
            print(f"   First value: {result.get('values', [])[0] if result.get('values') else 'N/A'}")
            print(f"   Last value: {result.get('values', [])[-1] if result.get('values') else 'N/A'}")

            # Check metrics
            metrics = result.get('metrics', {})
            print(f"   Total return: {metrics.get('total_return', 'N/A')}")
            print(f"   Annualized return: {metrics.get('annualized_return', 'N/A')}")

            # Check if it's treated as cash (should be flat line)
            values = result.get('values', [])
            if len(values) > 1:
                is_flat = all(abs(v - values[0]) < 0.01 for v in values)
                print(f"   Is flat line (cash treatment): {is_flat}")
        else:
            print(f"   Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   Exception: {e}")

    # Test 2: Mixed portfolio (AAPL + 0100.HK)
    print("\n2. Testing mixed portfolio (AAPL + 0100.HK):")
    payload = {
        "portfolio": {"AAPL": 50.0, "0100.HK": 50.0},
        "start_date": "2025-04-03",
        "end_date": "2026-04-03",
        "rebalance_freq": "none",
        "initial_investment": 10000
    }

    try:
        response = requests.post(f"{base_url}/analyze", json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"   Success! Status: {result.get('status', 'N/A')}")
            print(f"   Portfolio values length: {len(result.get('values', []))}")

            # Check metrics
            metrics = result.get('metrics', {})
            print(f"   Total return: {metrics.get('total_return', 'N/A')}")
            print(f"   Annualized return: {metrics.get('annualized_return', 'N/A')}")

            # Check current weights
            current_weights = result.get('current_weights', {})
            print(f"   Current weights: {current_weights}")
        else:
            print(f"   Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   Exception: {e}")

    # Test 3: AAPL alone (should work normally)
    print("\n3. Testing AAPL alone (normal stock with data):")
    payload = {
        "portfolio": {"AAPL": 100.0},
        "start_date": "2025-04-03",
        "end_date": "2026-04-03",
        "rebalance_freq": "none",
        "initial_investment": 10000
    }

    try:
        response = requests.post(f"{base_url}/analyze", json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"   Success! Status: {result.get('status', 'N/A')}")

            # Check metrics
            metrics = result.get('metrics', {})
            print(f"   Total return: {metrics.get('total_return', 'N/A')}")
            print(f"   Annualized return: {metrics.get('annualized_return', 'N/A')}")

            # Check that values change (not flat)
            values = result.get('values', [])
            if len(values) > 1:
                is_flat = all(abs(v - values[0]) < 0.01 for v in values)
                print(f"   Is flat line: {is_flat} (should be False)")
        else:
            print(f"   Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   Exception: {e}")

    print("\n" + "=" * 60)
    print("Test completed.")

if __name__ == '__main__':
    test_analyze_endpoint()