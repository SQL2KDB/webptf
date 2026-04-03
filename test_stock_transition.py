#!/usr/bin/env python3
"""
Test script to reproduce the issue with stocks that start trading during analysis period.
Simulates a stock that starts trading in the middle of the analysis period.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def simulate_stock_transition():
    """Simulate a stock that starts trading in the middle of the analysis period."""

    # Create date range: April 3, 2025 to April 3, 2026 (business days)
    start_date = '2025-04-03'
    end_date = '2026-04-03'
    date_range = pd.date_range(start=start_date, end=end_date, freq='B')

    print(f"Date range: {len(date_range)} business days from {start_date} to {end_date}")

    # Stock starts trading on Jan 2, 2026 (approximately)
    start_trading_date = pd.Timestamp('2026-01-02')

    # Create price data: NaN before start_trading_date, then random prices after
    prices = []
    for date in date_range:
        if date < start_trading_date:
            prices.append(np.nan)  # No price before trading starts
        else:
            # Simulate some price movement after trading starts
            # Start at 100, then random walk
            if len(prices) == 0 or pd.isna(prices[-1]):
                current_price = 100.0
            else:
                # Random walk from previous price (but previous is NaN, so start at 100)
                current_price = 100.0 + np.random.normal(0, 2)
            prices.append(current_price)

    price_series = pd.Series(prices, index=date_range)

    print(f"\nPrice data summary:")
    print(f"  Total days: {len(price_series)}")
    print(f"  NaN days (before trading): {price_series.isna().sum()}")
    print(f"  Valid price days: {price_series.notna().sum()}")
    print(f"  First valid price date: {price_series[price_series.notna()].index[0] if price_series.notna().any() else 'None'}")
    print(f"  First valid price: {price_series[price_series.notna()].iloc[0] if price_series.notna().any() else 'None'}")

    # Now simulate what the current code would do
    print("\n--- Simulating current code logic ---")

    initial_investment = 10000.0
    target_weight = 1.0  # 100% in this stock

    # Check initial price
    initial_price = price_series.iloc[0]
    print(f"Initial price: {initial_price}")

    if pd.isna(initial_price) or initial_price == 0:
        print("Initial price is NaN or 0 - ticker added to no_initial_price_tickers")
        no_initial_price_tickers = {'0100.HK'}
        holdings = 0.0  # Line 611 in current code
    else:
        no_initial_price_tickers = set()
        holdings = target_weight * initial_investment / initial_price

    print(f"Initial holdings: {holdings}")

    # Simulate portfolio value calculation
    portfolio_values = []
    for i, (date, price) in enumerate(price_series.items()):
        # Current code logic (lines 637-640)
        if pd.isna(price) or price == 0:
            current_value = 0.0  # Line 638 - THIS IS THE BUG!
        else:
            current_value = holdings * price

        portfolio_values.append(current_value)

        # Check if price just appeared (lines 661-665)
        if (pd.notna(price) and price > 0) and ('0100.HK' in no_initial_price_tickers or holdings == 0):
            print(f"\nFirst price appears on {date}: {price}")
            if '0100.HK' in no_initial_price_tickers:
                no_initial_price_tickers.remove('0100.HK')
            print(f"  Should rebalance to buy shares at price {price}")
            print(f"  Current portfolio value before rebalance: {current_value}")

            # Rebalance logic (lines 717-720)
            if pd.isna(price) or price == 0:
                holdings = 0.0  # Line 718
            else:
                holdings = target_weight * current_value / price  # Line 720

            print(f"  Holdings after rebalance: {holdings}")
            print(f"  Portfolio value after rebalance: {holdings * price}")

    print(f"\nFinal portfolio value: {portfolio_values[-1]}")
    print(f"Expected final value (if cash preserved): ~{initial_investment} (plus/minus price movements)")
    print(f"Actual final value: {portfolio_values[-1]}")

    # Plot the portfolio values
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 6))
    plt.plot(date_range, portfolio_values, label='Portfolio Value (Current Logic)')
    plt.axhline(y=initial_investment, color='r', linestyle='--', label='Initial Investment (Cash)')
    plt.axvline(x=start_trading_date, color='g', linestyle=':', label='Stock Starts Trading')
    plt.xlabel('Date')
    plt.ylabel('Portfolio Value ($)')
    plt.title('Portfolio Value with Current Logic (Bug)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('portfolio_bug.png')
    print("\nChart saved as 'portfolio_bug.png'")

    return price_series, portfolio_values

def test_fixed_logic(price_series):
    """Test what the fixed logic should do."""
    print("\n--- Testing fixed logic ---")

    initial_investment = 10000.0
    target_weight = 1.0  # 100% in this stock

    # Track cash separately
    cash = initial_investment
    holdings = 0.0
    portfolio_values_fixed = []

    for i, (date, price) in enumerate(price_series.items()):
        # Calculate portfolio value: cash + holdings * price
        if pd.isna(price) or price == 0:
            stock_value = 0.0
        else:
            stock_value = holdings * price

        current_value = cash + stock_value
        portfolio_values_fixed.append(current_value)

        # Check if price just appeared
        if (pd.notna(price) and price > 0) and holdings == 0:
            print(f"\nFirst price appears on {date}: {price}")
            print(f"  Cash before investing: {cash}")
            print(f"  Investing cash according to target weight {target_weight}")

            # Invest the cash
            shares_to_buy = target_weight * cash / price
            holdings = shares_to_buy
            cash = cash * (1 - target_weight)  # For 100% weight, cash becomes 0

            print(f"  Bought {shares_to_buy:.2f} shares at price {price}")
            print(f"  Holdings after: {holdings}")
            print(f"  Cash after: {cash}")
            print(f"  Portfolio value after investing: {cash + holdings * price}")

    print(f"\nFinal portfolio value (fixed logic): {portfolio_values_fixed[-1]}")

    # Plot comparison
    import matplotlib.pyplot as plt
    plt.figure(figsize=(12, 6))

    # Get portfolio values from current logic (simplified)
    portfolio_values_current = []
    holdings_current = 0.0
    for i, (date, price) in enumerate(price_series.items()):
        if pd.isna(price) or price == 0:
            current_value = 0.0
        else:
            current_value = holdings_current * price
        portfolio_values_current.append(current_value)

        # Simulate first price detection and rebalance
        if (pd.notna(price) and price > 0) and holdings_current == 0:
            holdings_current = target_weight * current_value / price  # current_value is 0!

    plt.plot(price_series.index, portfolio_values_current, label='Current Logic (Bug)', alpha=0.7)
    plt.plot(price_series.index, portfolio_values_fixed, label='Fixed Logic', linewidth=2)
    plt.axhline(y=initial_investment, color='r', linestyle='--', label='Initial Investment')
    plt.axvline(x=pd.Timestamp('2026-01-02'), color='g', linestyle=':', label='Stock Starts Trading')
    plt.xlabel('Date')
    plt.ylabel('Portfolio Value ($)')
    plt.title('Comparison: Current vs Fixed Logic')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('portfolio_comparison.png')
    print("\nComparison chart saved as 'portfolio_comparison.png'")

    return portfolio_values_fixed

if __name__ == '__main__':
    print("Testing stock transition from cash to trading...")
    price_series, portfolio_values_current = simulate_stock_transition()
    portfolio_values_fixed = test_fixed_logic(price_series)