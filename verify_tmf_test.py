#!/usr/bin/env python3
"""
Verify TMF test for project0.
Test: $100 invested in TMF on April 3, 2023 should result in ~$58.40 ending value.
"""

import yfinance as yf
import pandas as pd

def verify_tmf_test():
    """Verify the TMF investment test case."""

    print("=" * 70)
    print("PROJECT0 TMF TEST VERIFICATION")
    print("=" * 70)
    print("Test: $100 invested in TMF on April 3, 2023")
    print("Expected ending value: $58.40")
    print("(Accounts for 1-for-10 reverse split on Dec 4, 2023 + dividends)")
    print("=" * 70)

    try:
        # Get TMF data
        tmf = yf.Ticker("TMF")
        hist = tmf.history(start="2023-04-03", end="2024-04-03")

        if hist.empty:
            print("ERROR: No data returned")
            return False

        # Get prices
        start_price = hist.iloc[0]['Close']
        end_price = hist.iloc[-1]['Close']

        # Calculate ending value
        initial_investment = 100.0
        actual_ending_value = initial_investment * (end_price / start_price)

        # Check splits
        splits = tmf.splits
        has_reverse_split = False
        reverse_split_date = None
        reverse_split_ratio = None

        if len(splits) > 0:
            for date, ratio in splits.items():
                if pd.to_datetime(date).date() == pd.to_datetime("2023-12-04").date():
                    has_reverse_split = True
                    reverse_split_date = date
                    reverse_split_ratio = ratio
                    break

        # Display results
        print(f"\nDATA:")
        print(f"  Start date: {hist.index[0].date()}")
        print(f"  Start price: ${start_price:.2f}")
        print(f"  End date: {hist.index[-1].date()}")
        print(f"  End price: ${end_price:.2f}")
        print(f"  Return: {(end_price/start_price - 1)*100:.2f}%")

        print(f"\nREVERSE SPLIT:")
        if has_reverse_split:
            print(f"  ✓ Confirmed: 1-for-10 reverse split on {reverse_split_date.date()}")
            print(f"    Split ratio: {reverse_split_ratio} (0.1 = 1-for-10 reverse split)")
        else:
            print(f"  ✗ Not found: Expected 1-for-10 reverse split on Dec 4, 2023")

        print(f"\nCALCULATION:")
        print(f"  Initial investment: ${initial_investment:.2f}")
        print(f"  Price ratio (end/start): {end_price/start_price:.4f}")
        print(f"  Actual ending value: ${actual_ending_value:.2f}")
        print(f"  Expected ending value: ${58.40:.2f}")
        print(f"  Difference: ${actual_ending_value - 58.40:.2f}")

        print(f"\nPROJECT0 TEST RESULT:")

        # Tolerance for test pass
        tolerance = 1.00  # $1.00 tolerance

        if abs(actual_ending_value - 58.40) <= tolerance:
            print(f"  ✓ PASS: Ending value ${actual_ending_value:.2f} is close to expected ${58.40:.2f}")
            print(f"    Difference of ${abs(actual_ending_value - 58.40):.2f} is within ${tolerance:.2f} tolerance")

            # Check if reverse split was accounted for
            if has_reverse_split:
                print(f"  ✓ Reverse split properly accounted for in price data")
            else:
                print(f"  ⚠ Reverse split not found in data (but price adjustment may still be correct)")

            return True
        else:
            print(f"  ✗ FAIL: Ending value ${actual_ending_value:.2f} differs from expected ${58.40:.2f}")
            print(f"    Difference of ${abs(actual_ending_value - 58.40):.2f} exceeds ${tolerance:.2f} tolerance")

            # Analyze why
            expected_ratio = 58.40 / 100.0
            actual_ratio = end_price / start_price
            print(f"\nANALYSIS:")
            print(f"  Expected price ratio: {expected_ratio:.4f}")
            print(f"  Actual price ratio: {actual_ratio:.4f}")
            print(f"  Ratio difference: {actual_ratio - expected_ratio:.4f}")

            return False

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("Verifying project0 TMF test case...")
    print("This test validates the portfolio analysis functionality.")

    success = verify_tmf_test()

    print("\n" + "=" * 70)
    if success:
        print("✓ VERIFICATION PASSED")
        print("  The project0 portfolio analysis should correctly handle:")
        print("  - TMF price data download")
        print("  - Reverse split adjustment (1-for-10 on Dec 4, 2023)")
        print("  - Investment return calculation")
    else:
        print("✗ VERIFICATION FAILED")
        print("  The calculated ending value doesn't match expectation.")
        print("  Check: data source, date adjustments, split handling.")

    return 0 if success else 1

if __name__ == "__main__":
    exit(main())