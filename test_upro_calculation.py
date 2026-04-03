#!/usr/bin/env python3
"""
Test UPRO calculation for the same period as TMF test.
Period: April 3, 2023 to April 3, 2024
"""

import yfinance as yf
import pandas as pd

def analyze_upro_performance():
    """Analyze UPRO performance from April 3, 2023 to April 3, 2024."""

    start_date = "2023-04-03"
    end_date = "2024-04-03"
    initial_investment = 100.0

    print("=" * 70)
    print("UPRO PERFORMANCE ANALYSIS")
    print("=" * 70)
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial investment: ${initial_investment:.2f}")
    print("=" * 70)

    try:
        # Get UPRO data
        print("\nDownloading UPRO data...")
        upro = yf.Ticker("UPRO")
        hist = upro.history(start=start_date, end=end_date)

        if hist.empty:
            print("ERROR: No historical data returned")
            return None

        print(f"Historical data shape: {hist.shape}")
        print(f"Columns: {hist.columns.tolist()}")

        # Get start and end prices
        start_price = hist.iloc[0]['Close']
        end_price = hist.iloc[-1]['Close']

        # Calculate return
        return_pct = (end_price / start_price - 1) * 100
        ending_value = initial_investment * (end_price / start_price)

        # Display results
        print(f"\nPRICE DATA:")
        print(f"  Start date: {hist.index[0].date()}")
        print(f"  Start price: ${start_price:.2f}")
        print(f"  End date: {hist.index[-1].date()}")
        print(f"  End price: ${end_price:.2f}")
        print(f"  Return: {return_pct:.2f}%")

        print(f"\nINVESTMENT RESULT:")
        print(f"  Initial investment: ${initial_investment:.2f}")
        print(f"  Ending value: ${ending_value:.2f}")
        print(f"  Gain/Loss: ${ending_value - initial_investment:.2f}")

        # Check for dividends and splits
        print(f"\nCORPORATE ACTIONS:")

        # Dividends
        dividends = upro.dividends
        if len(dividends) > 0:
            dividends_in_range = dividends[(dividends.index >= start_date) & (dividends.index <= end_date)]
            if len(dividends_in_range) > 0:
                print(f"  Dividends in period: {len(dividends_in_range)}")
                total_dividends = dividends_in_range.sum()
                print(f"  Total dividends per share: ${total_dividends:.4f}")
            else:
                print("  No dividends in this period")
        else:
            print("  No dividends found")

        # Splits
        splits = upro.splits
        if len(splits) > 0:
            splits_in_range = splits[(splits.index >= start_date) & (splits.index <= end_date)]
            if len(splits_in_range) > 0:
                print(f"  Splits in period: {len(splits_in_range)}")
                for date, ratio in splits_in_range.items():
                    print(f"    {date.date()}: {ratio}")
            else:
                print("  No splits in this period")
        else:
            print("  No splits found")

        # Compare with S&P 500 for context
        print(f"\nCOMPARISON WITH S&P 500 (SPY):")
        spy = yf.Ticker("SPY")
        spy_hist = spy.history(start=start_date, end=end_date)
        if not spy_hist.empty:
            spy_start = spy_hist.iloc[0]['Close']
            spy_end = spy_hist.iloc[-1]['Close']
            spy_return = (spy_end / spy_start - 1) * 100
            print(f"  SPY return: {spy_return:.2f}%")
            print(f"  UPRO return: {return_pct:.2f}%")
            print(f"  UPRO leverage multiple: {return_pct/spy_return:.2f}x (expected ~3x)")

        return {
            'start_price': start_price,
            'end_price': end_price,
            'return_pct': return_pct,
            'ending_value': ending_value,
            'start_date': hist.index[0].date(),
            'end_date': hist.index[-1].date()
        }

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("UPRO Performance Analysis")
    print(f"Period: April 3, 2023 to April 3, 2024")
    print("=" * 70)

    result = analyze_upro_performance()

    if result:
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        print(f"$100 invested in UPRO on {result['start_date']}:")
        print(f"  Would be worth ${result['ending_value']:.2f} on {result['end_date']}")
        print(f"  Return: {result['return_pct']:.2f}%")
        print(f"  Gain/Loss: ${result['ending_value'] - 100:.2f}")

        # Compare with TMF result
        print(f"\nCOMPARISON WITH TMF:")
        print(f"  TMF return (from previous test): -42.00%")
        print(f"  TMF ending value: $58.00")
        print(f"  UPRO return: {result['return_pct']:.2f}%")
        print(f"  UPRO ending value: ${result['ending_value']:.2f}")

    return 0

if __name__ == "__main__":
    exit(main())