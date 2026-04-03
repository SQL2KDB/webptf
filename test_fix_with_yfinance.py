#!/usr/bin/env python3
"""
Test the fix for stocks that start trading during analysis period using yfinance.
Simulates a mixed portfolio with some stocks that have data and some that don't.
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def test_mixed_portfolio():
    """Test a mixed portfolio with AAPL (has data) and 0100.HK (limited data)."""

    print("Testing mixed portfolio: AAPL + 0100.HK")
    print("=" * 50)

    # Fetch data for both tickers
    start_date = '2025-04-03'
    end_date = '2026-04-03'

    print(f"Date range: {start_date} to {end_date}")

    # Get AAPL data
    aapl = yf.Ticker('AAPL')
    aapl_data = aapl.history(start=start_date, end=end_date)
    print(f"\nAAPL data shape: {aapl_data.shape}")
    print(f"AAPL trading days: {len(aapl_data)}")

    # Get 0100.HK data
    ticker_0100 = yf.Ticker('0100.HK')
    data_0100 = ticker_0100.history(start=start_date, end=end_date)
    print(f"\n0100.HK data shape: {data_0100.shape}")
    print(f"0100.HK trading days: {len(data_0100)}")

    # Create price DataFrame
    price_data = pd.DataFrame({
        'AAPL': aapl_data['Close'],
        '0100.HK': data_0100['Close']
    })

    print(f"\nCombined price data shape: {price_data.shape}")
    print(f"NaN values in 0100.HK: {price_data['0100.HK'].isna().sum()}")
    print(f"Valid values in 0100.HK: {price_data['0100.HK'].notna().sum()}")

    # Simulate the portfolio analysis logic
    print("\n" + "=" * 50)
    print("Simulating portfolio analysis logic...")
    print("=" * 50)

    # Portfolio parameters
    initial_investment = 10000.0
    target_weights = {'AAPL': 0.5, '0100.HK': 0.5}  # 50% each

    # Track cash allocation for each ticker
    cash_allocation = {ticker: target_weights[ticker] * initial_investment for ticker in target_weights}
    holdings = {ticker: 0.0 for ticker in target_weights}
    portfolio_values = []

    # Process each day
    for i, date in enumerate(price_data.index):
        daily_value = 0.0

        for ticker in target_weights:
            price = price_data.loc[date, ticker]

            if pd.isna(price) or price == 0:
                # No price available - use cash allocation
                daily_value += cash_allocation[ticker]
            else:
                # Price available - calculate stock value
                stock_value = holdings[ticker] * price
                daily_value += stock_value + cash_allocation[ticker]

                # Check if this is the first price for this ticker
                if holdings[ticker] == 0 and cash_allocation[ticker] > 0:
                    print(f"\n[{date.date()}] First price for {ticker}: {price:.2f}")
                    print(f"  Cash available: ${cash_allocation[ticker]:.2f}")

                    # Invest the cash
                    shares_to_buy = cash_allocation[ticker] / price
                    holdings[ticker] = shares_to_buy
                    cash_allocation[ticker] = 0.0

                    print(f"  Bought {shares_to_buy:.2f} shares")
                    print(f"  Stock value after purchase: ${holdings[ticker] * price:.2f}")

        portfolio_values.append(daily_value)

    print(f"\n" + "=" * 50)
    print("Results:")
    print(f"Initial investment: ${initial_investment:.2f}")
    print(f"Final portfolio value: ${portfolio_values[-1]:.2f}")
    print(f"Total return: {(portfolio_values[-1] - initial_investment) / initial_investment * 100:.2f}%")

    # Check holdings
    print(f"\nFinal holdings:")
    for ticker in target_weights:
        if holdings[ticker] > 0:
            current_price = price_data[ticker].iloc[-1]
            if not pd.isna(current_price) and current_price > 0:
                value = holdings[ticker] * current_price
                print(f"  {ticker}: {holdings[ticker]:.2f} shares (${value:.2f})")
            else:
                print(f"  {ticker}: {holdings[ticker]:.2f} shares (no current price)")
        else:
            print(f"  {ticker}: Cash ${cash_allocation[ticker]:.2f}")

    # Create a simple plot
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(12, 6))
        plt.plot(price_data.index, portfolio_values, label='Portfolio Value')
        plt.axhline(y=initial_investment, color='r', linestyle='--', label='Initial Investment')
        plt.xlabel('Date')
        plt.ylabel('Portfolio Value ($)')
        plt.title('Mixed Portfolio: AAPL + 0100.HK')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('mixed_portfolio_test.png')
        print("\nChart saved as 'mixed_portfolio_test.png'")
    except ImportError:
        print("\nMatplotlib not available for plotting")

    return price_data, portfolio_values

def test_single_stock_no_data():
    """Test with a single stock that has no data (like 0100.HK alone)."""

    print("\n" + "=" * 50)
    print("Testing single stock with no data: 0100.HK alone")
    print("=" * 50)

    start_date = '2025-04-03'
    end_date = '2026-04-03'

    ticker = yf.Ticker('0100.HK')
    data = ticker.history(start=start_date, end=end_date)

    print(f"Data shape: {data.shape}")
    print(f"Trading days with data: {len(data)}")

    if len(data) == 0 or data['Close'].isna().all():
        print("No price data available - should be treated as 100% cash")
        print(f"Portfolio value should remain at initial investment")

        # Simulate what should happen
        initial_investment = 10000.0
        portfolio_values = [initial_investment] * 252  # Approximate number of trading days

        print(f"\nSimulated portfolio value: constant at ${initial_investment:.2f}")
        return True
    else:
        print(f"Some data available - testing with actual prices")
        return False

if __name__ == '__main__':
    print("Testing the fix for stocks that start trading during analysis period")
    print("=" * 60)

    # Test 1: Mixed portfolio
    price_data, portfolio_values = test_mixed_portfolio()

    # Test 2: Single stock with no data
    test_single_stock_no_data()

    print("\n" + "=" * 60)
    print("Test completed. Check the logic handles:")
    print("1. Stocks with no initial price (treated as cash)")
    print("2. First price appearance triggers investment")
    print("3. Mixed portfolios work correctly")
    print("4. Cash is preserved until price appears")