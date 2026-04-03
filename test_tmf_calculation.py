#!/usr/bin/env python3
"""
Test TMF calculation with reverse split and dividends.
Test case: $100 invested in TMF on April 3rd, 2023 should result in $58.40 ending value.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def test_tmf_calculation():
    """Test TMF investment calculation with reverse split."""

    # Test parameters
    start_date = "2023-04-03"
    end_date = "2024-04-03"  # One year later
    initial_investment = 100.0
    expected_ending_value = 58.40

    print(f"Testing TMF investment calculation")
    print(f"Start date: {start_date}")
    print(f"End date: {end_date}")
    print(f"Initial investment: ${initial_investment:.2f}")
    print(f"Expected ending value: ${expected_ending_value:.2f}")
    print("=" * 60)

    try:
        # Download TMF data
        print(f"Downloading TMF data from {start_date} to {end_date}...")
        data = yf.download('TMF', start=start_date, end=end_date, progress=False)

        if data.empty:
            print("ERROR: Empty data returned")
            return False

        print(f"Data shape: {data.shape}")
        print(f"Data columns: {data.columns.tolist()}")

        # Check for adjusted close prices
        if 'Adj Close' in data.columns:
            prices = data['Adj Close']
            print("Using 'Adj Close' column (includes dividends and splits)")
        elif 'Close' in data.columns:
            prices = data['Close']
            print("Using 'Close' column (raw closing prices)")
        else:
            prices = data.iloc[:, 0]
            print(f"Using first column: {data.columns[0]}")

        # Check if we have data for the start date
        start_date_dt = pd.to_datetime(start_date)
        if start_date_dt not in prices.index:
            # Find the next trading day
            mask = prices.index >= start_date_dt
            if mask.any():
                actual_start_date = prices.index[mask][0]
                print(f"Start date {start_date} not a trading day, using {actual_start_date.date()}")
                start_date_dt = actual_start_date
            else:
                print(f"ERROR: No data available after {start_date}")
                return False

        # Check if we have data for the end date
        end_date_dt = pd.to_datetime(end_date)
        if end_date_dt not in prices.index:
            # Find the previous trading day
            mask = prices.index <= end_date_dt
            if mask.any():
                actual_end_date = prices.index[mask][-1]
                print(f"End date {end_date} not a trading day, using {actual_end_date.date()}")
                end_date_dt = actual_end_date
            else:
                print(f"ERROR: No data available before {end_date}")
                return False

        # Get prices for start and end dates
        start_price = prices.loc[start_date_dt]
        end_price = prices.loc[end_date_dt]

        print(f"\nPrice data:")
        print(f"Start price on {start_date_dt.date()}: ${start_price:.2f}")
        print(f"End price on {end_date_dt.date()}: ${end_price:.2f}")

        # Calculate simple return
        simple_return = (end_price / start_price - 1) * 100
        ending_value_simple = initial_investment * (end_price / start_price)

        print(f"\nSimple calculation (ignoring dividends):")
        print(f"Return: {simple_return:.2f}%")
        print(f"Ending value: ${ending_value_simple:.2f}")

        # Check for reverse split (December 4, 2023)
        reverse_split_date = "2023-12-04"
        reverse_split_date_dt = pd.to_datetime(reverse_split_date)

        if reverse_split_date_dt in prices.index:
            price_before_split = None
            price_after_split = None

            # Try to get price on the split date
            if reverse_split_date_dt in prices.index:
                price_on_split = prices.loc[reverse_split_date_dt]
                print(f"\nPrice on reverse split date ({reverse_split_date}): ${price_on_split:.2f}")

            # Look for price changes around the split date
            dates_around_split = prices.index[
                (prices.index >= reverse_split_date_dt - timedelta(days=5)) &
                (prices.index <= reverse_split_date_dt + timedelta(days=5))
            ]

            if len(dates_around_split) > 0:
                print(f"\nPrices around reverse split date:")
                for date in dates_around_split:
                    print(f"  {date.date()}: ${prices.loc[date]:.2f}")

        # Calculate actual ending value based on adjusted close
        # Adjusted close should already account for splits and dividends
        actual_ending_value = initial_investment * (end_price / start_price)

        print(f"\nActual calculation (using adjusted close):")
        print(f"Ending value: ${actual_ending_value:.2f}")
        print(f"Expected: ${expected_ending_value:.2f}")
        print(f"Difference: ${actual_ending_value - expected_ending_value:.2f}")

        # Check if result matches expected
        tolerance = 0.10  # $0.10 tolerance
        if abs(actual_ending_value - expected_ending_value) <= tolerance:
            print(f"\n✓ TEST PASSED: Ending value ${actual_ending_value:.2f} matches expected ${expected_ending_value:.2f} within tolerance")
            return True
        else:
            print(f"\n✗ TEST FAILED: Ending value ${actual_ending_value:.2f} does not match expected ${expected_ending_value:.2f}")
            print(f"  Difference: ${abs(actual_ending_value - expected_ending_value):.2f}")

            # Try to understand the discrepancy
            print(f"\nAnalyzing discrepancy:")
            print(f"  Start price: ${start_price:.2f}")
            print(f"  End price: ${end_price:.2f}")
            print(f"  Price ratio (end/start): {end_price/start_price:.4f}")
            print(f"  Expected ratio for ${expected_ending_value} from ${initial_investment}: {expected_ending_value/initial_investment:.4f}")

            return False

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("TMF Investment Calculation Test")
    print("=" * 60)
    print("Testing: $100 invested in TMF on April 3, 2023")
    print("Expected ending value: $58.40 (accounting for 1-for-10 reverse split on Dec 4, 2023 and dividends)")
    print("=" * 60)

    success = test_tmf_calculation()

    print("\n" + "=" * 60)
    if success:
        print("✓ All tests passed")
    else:
        print("✗ Tests failed")

    return 0 if success else 1

if __name__ == "__main__":
    exit(main())