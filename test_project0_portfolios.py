#!/usr/bin/env python3
"""
Test project0 with various UPRO/TMF portfolio combinations.
"""

import json

def generate_test_cases():
    """Generate test cases for project0 application."""

    start_date = "2023-04-03"
    end_date = "2024-04-03"
    initial_investment = 100

    test_cases = [
        {
            "name": "100% UPRO",
            "portfolio": {"UPRO": 100},
            "expected_return": 77.95,  # From our analysis
            "expected_value": 177.95
        },
        {
            "name": "100% TMF",
            "portfolio": {"TMF": 100},
            "expected_return": -42.00,  # From our analysis
            "expected_value": 58.00
        },
        {
            "name": "60% UPRO / 40% TMF (HFEA)",
            "portfolio": {"UPRO": 60, "TMF": 40},
            "expected_return": 29.97,  # From our analysis
            "expected_value": 129.97
        },
        {
            "name": "50% UPRO / 50% TMF",
            "portfolio": {"UPRO": 50, "TMF": 50},
            "expected_return": 17.97,  # From our analysis
            "expected_value": 117.97
        },
        {
            "name": "40% UPRO / 60% TMF",
            "portfolio": {"UPRO": 40, "TMF": 60},
            "expected_return": 5.98,  # From our analysis
            "expected_value": 105.98
        }
    ]

    # Create JSON files for each test case
    print("=" * 80)
    print("PROJECT0 PORTFOLIO TEST CASES")
    print("=" * 80)
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial investment: ${initial_investment}")
    print("=" * 80)

    for i, test_case in enumerate(test_cases):
        test_data = {
            "portfolio": test_case["portfolio"],
            "start_date": start_date,
            "end_date": end_date,
            "rebalance_freq": "none",  # No rebalancing for simple test
            "initial_investment": initial_investment
        }

        filename = f"test_portfolio_{i+1}.json"
        with open(filename, 'w') as f:
            json.dump(test_data, f, indent=2)

        print(f"\nTest Case {i+1}: {test_case['name']}")
        print(f"  File: {filename}")
        print(f"  Portfolio: {test_case['portfolio']}")
        print(f"  Expected return: {test_case['expected_return']:.2f}%")
        print(f"  Expected ending value: ${test_case['expected_value']:.2f}")

        # Show curl command
        print(f"  Test command:")
        print(f"    curl -X POST http://localhost:5000/analyze \\")
        print(f"      -H 'Content-Type: application/json' \\")
        print(f"      -d @{filename}")

    # Create a combined test file
    combined_test = {
        "test_cases": test_cases,
        "period": f"{start_date} to {end_date}",
        "initial_investment": initial_investment,
        "notes": "Expected values based on yfinance analysis. Actual project0 results may vary slightly."
    }

    with open("test_portfolio_summary.json", 'w') as f:
        json.dump(combined_test, f, indent=2)

    print("\n" + "=" * 80)
    print("HOW TO TEST PROJECT0")
    print("=" * 80)
    print("1. Start the Flask app:")
    print("   source venv/bin/activate && python src/app.py")
    print("\n2. In another terminal, test each portfolio:")
    print("   curl -X POST http://localhost:5000/analyze \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d @test_portfolio_1.json")
    print("\n3. Check the response for 'portfolio_values' array.")
    print("   The last value should be close to the expected value.")
    print("\n4. Also check 'total_return' in the response.")
    print("\n5. Repeat for each test file (test_portfolio_2.json, etc.)")

    print("\n" + "=" * 80)
    print("EXPECTED RESULTS SUMMARY")
    print("=" * 80)
    print(f"{'Portfolio':<25} {'Return':>10} {'Ending Value':>15}")
    print("-" * 55)

    for test_case in test_cases:
        print(f"{test_case['name']:<25} {test_case['expected_return']:>9.2f}% ${test_case['expected_value']:>13.2f}")

    print("\nNote: These are approximate values. Actual project0 results")
    print("may differ slightly due to:")
    print("  - Date alignment (trading days vs calendar days)")
    print("  - Dividend handling")
    print("  - Price data source differences")

def main():
    print("Generating project0 portfolio test cases...")
    generate_test_cases()
    return 0

if __name__ == "__main__":
    exit(main())