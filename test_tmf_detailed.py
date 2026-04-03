#!/usr/bin/env python3
"""
Detailed test of TMF calculation with reverse split and dividends.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def analyze_tmf_performance():
    """Analyze TMF performance from April 3, 2023 to April 3, 2024."""

    start_date = "2023-04-03"
    end_date = "2024-04-03"
    initial_investment = 100.0
    expected_ending_value = 58.40

    print("=" * 70)
    print("TMF PERFORMANCE ANALYSIS")
    print("=" * 70)
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial investment: ${initial_investment:.2f}")
    print(f"Expected ending value: ${expected_ending_value:.2f}")
    print("=" * 70)

    try:
        # Download data with actions to get dividends and splits
        print("\nDownloading TMF data with actions (dividends and splits)...")
        tmf = yf.Ticker("TMF")

        # Get historical data
        hist = tmf.history(start=start_date, end=end_date)
        print(f"Historical data shape: {hist.shape}")
        print(f"Columns: {hist.columns.tolist()}")

        if hist.empty:
            print("ERROR: No historical data returned")
            return False

        # Check for dividends and splits
        print("\nChecking for corporate actions...")

        # Get dividends
        dividends = tmf.dividends
        if len(dividends) > 0:
            print(f"Dividends found: {len(dividends)}")
            # Filter to our date range
            dividends_in_range = dividends[(dividends.index >= start_date) & (dividends.index <= end_date)]
            if len(dividends_in_range) > 0:
                print(f"Dividends in date range: {len(dividends_in_range)}")
                for date, amount in dividends_in_range.items():
                    print(f"  {date.date()}: ${amount:.4f} per share")
                total_dividends = dividends_in_range.sum()
                print(f"Total dividends per share in period: ${total_dividends:.4f}")
            else:
                print("No dividends in the specified date range")
        else:
            print("No dividends found")

        # Get splits
        splits = tmf.splits
        if len(splits) > 0:
            print(f"\nSplits found: {len(splits)}")
            for date, ratio in splits.items():
                print(f"  {date.date()}: {ratio}")

            # Check for reverse split around December 4, 2023
            reverse_split_date = pd.to_datetime("2023-12-04")
            splits_in_range = splits[(splits.index >= start_date) & (splits.index <= end_date)]

            if len(splits_in_range) > 0:
                print(f"\nSplits in date range: {len(splits_in_range)}")
                for date, ratio in splits_in_range.items():
                    print(f"  {date.date()}: {ratio}")
                    if date.date() == reverse_split_date.date():
                        print(f"    → This is the 1-for-10 reverse split (ratio {ratio})")
            else:
                print("No splits in the specified date range")
        else:
            print("\nNo splits found")

        # Analyze price data
        print("\n" + "=" * 70)
        print("PRICE ANALYSIS")
        print("=" * 70)

        # Get start and end prices
        start_price = hist.iloc[0]['Close']
        end_price = hist.iloc[-1]['Close']

        print(f"\nStart date: {hist.index[0].date()}")
        print(f"Start price (Close): ${start_price:.2f}")
        print(f"\nEnd date: {hist.index[-1].date()}")
        print(f"End price (Close): ${end_price:.2f}")

        # Simple return calculation
        simple_return_pct = (end_price / start_price - 1) * 100
        simple_ending_value = initial_investment * (end_price / start_price)

        print(f"\nSimple return (Close to Close): {simple_return_pct:.2f}%")
        print(f"Ending value (simple): ${simple_ending_value:.2f}")

        # Check for adjusted close
        if 'Adj Close' in hist.columns:
            start_adj = hist.iloc[0]['Adj Close']
            end_adj = hist.iloc[-1]['Adj Close']
            adj_return_pct = (end_adj / start_adj - 1) * 100
            adj_ending_value = initial_investment * (end_adj / start_adj)

            print(f"\nAdjusted Close analysis:")
            print(f"Start Adj Close: ${start_adj:.2f}")
            print(f"End Adj Close: ${end_adj:.2f}")
            print(f"Adjusted return: {adj_return_pct:.2f}%")
            print(f"Ending value (adjusted): ${adj_ending_value:.2f}")
        else:
            print("\nNote: 'Adj Close' column not available in data")
            print("Using Close prices instead")

        # Check prices around reverse split
        print("\n" + "=" * 70)
        print("REVERSE SPLIT ANALYSIS (Dec 4, 2023)")
        print("=" * 70)

        split_date = pd.to_datetime("2023-12-04")

        # Find trading days around split
        before_split = hist[hist.index < split_date]
        after_split = hist[hist.index >= split_date]

        if len(before_split) > 0 and len(after_split) > 0:
            last_before = before_split.iloc[-1]
            first_after = after_split.iloc[0]

            print(f"\nLast trading day before split: {before_split.index[-1].date()}")
            print(f"  Close price: ${last_before['Close']:.2f}")
            print(f"\nFirst trading day after split: {after_split.index[0].date()}")
            print(f"  Close price: ${first_after['Close']:.2f}")

            # Calculate implied split ratio from prices
            implied_ratio = first_after['Close'] / last_before['Close']
            print(f"\nImplied split ratio from prices: {implied_ratio:.6f}")
            print(f"  (Expected: ~0.1 for 1-for-10 reverse split)")

            # Adjust for split
            if implied_ratio < 0.2:  # Likely a reverse split
                print(f"\nAdjusting for {1/implied_ratio:.1f}-for-1 reverse split...")
                # To compare pre-split and post-split prices, we need to adjust
                # Post-split prices are already adjusted for the split
                # So if we had 1 share pre-split at price P, after 1-for-10 reverse split:
                # We have 0.1 shares at price 10*P

                # For our investment calculation:
                # If we bought at pre-split price, our shares get reduced by split ratio
                # But the adjusted close should handle this automatically
        else:
            print("Could not find data around split date")

        # Calculate expected vs actual
        print("\n" + "=" * 70)
        print("EXPECTED VS ACTUAL")
        print("=" * 70)

        # Use adjusted close if available, otherwise use close
        if 'Adj Close' in hist.columns:
            actual_ending_value = initial_investment * (hist.iloc[-1]['Adj Close'] / hist.iloc[0]['Adj Close'])
            price_ratio = hist.iloc[-1]['Adj Close'] / hist.iloc[0]['Adj Close']
            print(f"Using Adjusted Close prices (includes splits and dividends)")
        else:
            actual_ending_value = simple_ending_value
            price_ratio = end_price / start_price
            print(f"Using Close prices (may not account for splits and dividends)")

        print(f"\nPrice ratio (end/start): {price_ratio:.4f}")
        print(f"Actual ending value: ${actual_ending_value:.2f}")
        print(f"Expected ending value: ${expected_ending_value:.2f}")
        print(f"Difference: ${actual_ending_value - expected_ending_value:.2f}")

        expected_ratio = expected_ending_value / initial_investment
        print(f"\nExpected price ratio for ${expected_ending_value:.2f} from ${initial_investment:.2f}: {expected_ratio:.4f}")

        # Check result
        tolerance = 1.00  # $1.00 tolerance given potential data differences
        if abs(actual_ending_value - expected_ending_value) <= tolerance:
            print(f"\n✓ RESULT: Close match within tolerance")
            print(f"  Actual: ${actual_ending_value:.2f}, Expected: ${expected_ending_value:.2f}")
            return True
        else:
            print(f"\n✗ RESULT: Significant difference")
            print(f"  Actual: ${actual_ending_value:.2f}, Expected: ${expected_ending_value:.2f}")
            print(f"  Difference: ${abs(actual_ending_value - expected_ending_value):.2f}")

            # Calculate what the starting price would need to be
            required_start_price = end_price / expected_ratio
            print(f"\nTo get expected result ${expected_ending_value:.2f}:")
            print(f"  With end price ${end_price:.2f}, start price would need to be ${required_start_price:.2f}")
            print(f"  Actual start price was ${start_price:.2f}")

            return False

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("TMF Detailed Performance Analysis")
    print("Testing the claim: $100 invested in TMF on April 3, 2023 = $58.40 ending value")
    print("Account for: 1-for-10 reverse split on Dec 4, 2023 + dividends")
    print("=" * 70)

    success = analyze_tmf_performance()

    print("\n" + "=" * 70)
    if success:
        print("✓ Analysis complete - Result matches expectation within tolerance")
    else:
        print("✗ Analysis complete - Result does not match expectation")

    return 0 if success else 1

if __name__ == "__main__":
    exit(main())