#!/usr/bin/env python3
"""
Compare UPRO and TMF performance and test portfolio combinations.
Period: April 3, 2023 to April 3, 2024
"""

import yfinance as yf
import pandas as pd
import numpy as np

def get_asset_performance(ticker, start_date, end_date):
    """Get performance data for a single asset."""
    try:
        asset = yf.Ticker(ticker)
        hist = asset.history(start=start_date, end=end_date)

        if hist.empty:
            return None

        start_price = hist.iloc[0]['Close']
        end_price = hist.iloc[-1]['Close']
        return_pct = (end_price / start_price - 1) * 100

        return {
            'ticker': ticker,
            'start_price': start_price,
            'end_price': end_price,
            'return_pct': return_pct,
            'start_date': hist.index[0].date(),
            'end_date': hist.index[-1].date()
        }
    except Exception as e:
        print(f"Error getting data for {ticker}: {e}")
        return None

def calculate_portfolio_return(weights, returns):
    """Calculate portfolio return given weights and asset returns."""
    # Convert returns from percentages to decimals
    returns_decimal = [r / 100 for r in returns]
    portfolio_return = np.dot(weights, returns_decimal) * 100
    return portfolio_return

def analyze_portfolio_combinations():
    """Analyze different portfolio combinations of UPRO and TMF."""

    start_date = "2023-04-03"
    end_date = "2024-04-03"
    initial_investment = 100.0

    print("=" * 80)
    print("PORTFOLIO COMPARISON: UPRO vs TMF vs COMBINATIONS")
    print("=" * 80)
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial investment: ${initial_investment:.2f}")
    print("=" * 80)

    # Get individual asset performance
    print("\nINDIVIDUAL ASSET PERFORMANCE:")
    print("-" * 40)

    upro_data = get_asset_performance("UPRO", start_date, end_date)
    tmf_data = get_asset_performance("TMF", start_date, end_date)

    if not upro_data or not tmf_data:
        print("ERROR: Could not get data for one or both assets")
        return

    # Display individual results
    for data in [upro_data, tmf_data]:
        ending_value = initial_investment * (data['end_price'] / data['start_price'])
        print(f"\n{data['ticker']}:")
        print(f"  Start price ({data['start_date']}): ${data['start_price']:.2f}")
        print(f"  End price ({data['end_date']}): ${data['end_price']:.2f}")
        print(f"  Return: {data['return_pct']:.2f}%")
        print(f"  ${initial_investment:.2f} → ${ending_value:.2f}")
        print(f"  Gain/Loss: ${ending_value - initial_investment:.2f}")

    # Compare the two
    print(f"\nCOMPARISON:")
    print(f"  UPRO outperformed TMF by {upro_data['return_pct'] - tmf_data['return_pct']:.2f}%")
    print(f"  UPRO return: {upro_data['return_pct']:.2f}%")
    print(f"  TMF return: {tmf_data['return_pct']:.2f}%")

    # Analyze different portfolio combinations
    print("\n" + "=" * 80)
    print("PORTFOLIO COMBINATIONS (No Rebalancing)")
    print("=" * 80)

    portfolio_combinations = [
        {"name": "100% UPRO", "weights": [1.0, 0.0]},
        {"name": "75% UPRO / 25% TMF", "weights": [0.75, 0.25]},
        {"name": "60% UPRO / 40% TMF", "weights": [0.60, 0.40]},  # Common HFEA allocation
        {"name": "55% UPRO / 45% TMF", "weights": [0.55, 0.45]},  # Another common allocation
        {"name": "50% UPRO / 50% TMF", "weights": [0.50, 0.50]},
        {"name": "40% UPRO / 60% TMF", "weights": [0.40, 0.60]},
        {"name": "25% UPRO / 75% TMF", "weights": [0.25, 0.75]},
        {"name": "100% TMF", "weights": [0.0, 1.0]},
    ]

    print(f"\n{'Portfolio':<25} {'Return':>10} {'Ending Value':>15} {'Gain/Loss':>12}")
    print("-" * 65)

    returns = [upro_data['return_pct'], tmf_data['return_pct']]

    for portfolio in portfolio_combinations:
        port_return = calculate_portfolio_return(portfolio['weights'], returns)
        ending_value = initial_investment * (1 + port_return / 100)
        gain_loss = ending_value - initial_investment

        print(f"{portfolio['name']:<25} {port_return:>9.2f}% ${ending_value:>13.2f} ${gain_loss:>10.2f}")

    # Calculate correlation
    print("\n" + "=" * 80)
    print("CORRELATION ANALYSIS")
    print("=" * 80)

    # Get daily returns for correlation calculation
    try:
        # Download both tickers at once for aligned dates
        data = yf.download(["UPRO", "TMF"], start=start_date, end=end_date, progress=False)

        if not data.empty:
            # Extract close prices
            if isinstance(data.columns, pd.MultiIndex):
                if 'Close' in data.columns.get_level_values(0):
                    closes = data['Close']
                else:
                    closes = data.iloc[:, :2]  # First two columns
            else:
                closes = data[['Close']] if 'Close' in data.columns else data.iloc[:, :1]

            # Calculate daily returns
            daily_returns = closes.pct_change().dropna()

            if 'UPRO' in daily_returns.columns and 'TMF' in daily_returns.columns:
                correlation = daily_returns['UPRO'].corr(daily_returns['TMF'])
                print(f"Daily return correlation (UPRO vs TMF): {correlation:.4f}")

                if correlation < 0:
                    print(f"  Negative correlation ({correlation:.4f}) suggests diversification benefit")
                elif correlation < 0.3:
                    print(f"  Low correlation ({correlation:.4f}) suggests good diversification")
                else:
                    print(f"  Moderate correlation ({correlation:.4f})")
            else:
                print("Could not calculate correlation - column names not found")
        else:
            print("Could not calculate correlation - no data returned")

    except Exception as e:
        print(f"Could not calculate correlation: {e}")

    # Best and worst performing portfolios
    print("\n" + "=" * 80)
    print("KEY INSIGHTS")
    print("=" * 80)

    # Find best and worst
    portfolio_results = []
    for portfolio in portfolio_combinations:
        port_return = calculate_portfolio_return(portfolio['weights'], returns)
        portfolio_results.append({
            'name': portfolio['name'],
            'return': port_return,
            'weights': portfolio['weights']
        })

    best = max(portfolio_results, key=lambda x: x['return'])
    worst = min(portfolio_results, key=lambda x: x['return'])

    print(f"Best performing portfolio: {best['name']} ({best['return']:.2f}%)")
    print(f"Worst performing portfolio: {worst['name']} ({worst['return']:.2f}%)")

    # Calculate 60/40 portfolio (common HFEA allocation)
    hfea_return = calculate_portfolio_return([0.60, 0.40], returns)
    hfea_value = initial_investment * (1 + hfea_return / 100)

    print(f"\n'Hedgefundie's Excellent Adventure' (60% UPRO / 40% TMF):")
    print(f"  Return: {hfea_return:.2f}%")
    print(f"  ${initial_investment:.2f} → ${hfea_value:.2f}")
    print(f"  Gain/Loss: ${hfea_value - initial_investment:.2f}")

    # Compare with 100% UPRO
    print(f"\nComparison vs 100% UPRO:")
    print(f"  100% UPRO: {upro_data['return_pct']:.2f}% (${initial_investment * (1 + upro_data['return_pct']/100):.2f})")
    print(f"  60/40 HFEA: {hfea_return:.2f}% (${hfea_value:.2f})")
    print(f"  Difference: {hfea_return - upro_data['return_pct']:.2f}%")

    return {
        'upro': upro_data,
        'tmf': tmf_data,
        'portfolio_results': portfolio_results
    }

def main():
    print("UPRO vs TMF Portfolio Analysis")
    print(f"Period: April 3, 2023 to April 3, 2024")
    print("=" * 80)

    results = analyze_portfolio_combinations()

    if results:
        print("\n" + "=" * 80)
        print("CONCLUSION")
        print("=" * 80)

        upro_return = results['upro']['return_pct']
        tmf_return = results['tmf']['return_pct']

        print(f"For the period {results['upro']['start_date']} to {results['upro']['end_date']}:")
        print(f"1. UPRO (3x S&P 500) returned {upro_return:.2f}%")
        print(f"2. TMF (3x 20+ Year Treasuries) returned {tmf_return:.2f}%")
        print(f"3. UPRO significantly outperformed TMF by {upro_return - tmf_return:.2f}%")
        print(f"\nThis was a strong period for stocks (S&P 500 up ~28%)")
        print(f"and a poor period for long-term treasuries.")
        print(f"\nA 60/40 UPRO/TMF portfolio would have returned {calculate_portfolio_return([0.60, 0.40], [upro_return, tmf_return]):.2f}%")

    return 0

if __name__ == "__main__":
    exit(main())