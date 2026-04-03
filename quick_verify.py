#!/usr/bin/env python3
"""
Quick verification of UPRO and TMF calculations for project0.
"""

import yfinance as yf
import pandas as pd

def quick_verify():
    """Quick verification of both UPRO and TMF."""

    start_date = "2023-04-03"
    end_date = "2024-04-03"
    initial = 100.0

    print("=" * 70)
    print("QUICK VERIFICATION: UPRO & TMF")
    print("=" * 70)
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial investment: ${initial:.2f} each")
    print("=" * 70)

    results = {}

    for ticker in ["UPRO", "TMF"]:
        print(f"\n{ticker}:")
        print("-" * 40)

        try:
            # Get data
            asset = yf.Ticker(ticker)
            hist = asset.history(start=start_date, end=end_date)

            if hist.empty:
                print(f"  ERROR: No data for {ticker}")
                continue

            # Calculate
            start_price = hist.iloc[0]['Close']
            end_price = hist.iloc[-1]['Close']
            return_pct = (end_price / start_price - 1) * 100
            ending_value = initial * (end_price / start_price)

            # Store results
            results[ticker] = {
                'start_price': start_price,
                'end_price': end_price,
                'return_pct': return_pct,
                'ending_value': ending_value,
                'start_date': hist.index[0].date(),
                'end_date': hist.index[-1].date()
            }

            # Display
            print(f"  Start: ${start_price:.2f} ({results[ticker]['start_date']})")
            print(f"  End:   ${end_price:.2f} ({results[ticker]['end_date']})")
            print(f"  Return: {return_pct:.2f}%")
            print(f"  ${initial:.2f} → ${ending_value:.2f}")

            # Check for splits (especially for TMF)
            splits = asset.splits
            if len(splits) > 0:
                splits_in_range = splits[(splits.index >= start_date) & (splits.index <= end_date)]
                if len(splits_in_range) > 0:
                    print(f"  Splits in period: {len(splits_in_range)}")
                    for date, ratio in splits_in_range.items():
                        print(f"    {date.date()}: {ratio}")

        except Exception as e:
            print(f"  ERROR: {e}")

    # Summary
    if len(results) == 2:
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)

        upro = results["UPRO"]
        tmf = results["TMF"]

        print(f"{'Asset':<10} {'Return':>10} {'Ending Value':>15} {'Gain/Loss':>12}")
        print("-" * 55)

        for ticker, data in results.items():
            gain_loss = data['ending_value'] - initial
            print(f"{ticker:<10} {data['return_pct']:>9.2f}% ${data['ending_value']:>13.2f} ${gain_loss:>10.2f}")

        print(f"\nUPRO outperformed TMF by {upro['return_pct'] - tmf['return_pct']:.2f} percentage points")

        # Calculate 60/40 portfolio
        hfea_return = (0.60 * upro['return_pct'] + 0.40 * tmf['return_pct'])
        hfea_value = initial * (1 + hfea_return / 100)

        print(f"\n60% UPRO / 40% TMF (HFEA):")
        print(f"  Return: {hfea_return:.2f}%")
        print(f"  ${initial:.2f} → ${hfea_value:.2f}")
        print(f"  Gain/Loss: ${hfea_value - initial:.2f}")

        print(f"\nComparison vs 100% UPRO:")
        print(f"  100% UPRO: {upro['return_pct']:.2f}% (${upro['ending_value']:.2f})")
        print(f"  60/40 HFEA: {hfea_return:.2f}% (${hfea_value:.2f})")
        print(f"  Difference: {hfea_return - upro['return_pct']:.2f}%")

    print("\n" + "=" * 70)
    print("PROJECT0 TEST READY")
    print("=" * 70)
    print("Test data files have been created:")
    print("  test_portfolio_1.json - 100% UPRO")
    print("  test_portfolio_2.json - 100% TMF")
    print("  test_portfolio_3.json - 60% UPRO / 40% TMF")
    print("\nTo test project0:")
    print("1. Start app: python src/app.py")
    print("2. Test: curl -X POST http://localhost:5000/analyze \\")
    print("          -H 'Content-Type: application/json' \\")
    print("          -d @test_portfolio_1.json")

def main():
    print("Quick verification of UPRO and TMF calculations")
    quick_verify()
    return 0

if __name__ == "__main__":
    exit(main())