#!/usr/bin/env python3
"""
Debug script to see exactly what happens with 0100.HK in the portfolio analysis.
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

def debug_0100_hk():
    """Debug 0100.HK data fetching and processing."""

    print("Debugging 0100.HK analysis")
    print("=" * 60)

    # Simulate what the app does
    tickers = ['0100.HK']
    start_date = '2025-04-03'
    end_date = '2026-04-03'

    print(f"Tickers: {tickers}")
    print(f"Date range: {start_date} to {end_date}")

    # Download data like the app does
    print("\n1. Downloading data with yf.download...")
    data = yf.download(
        tickers,
        start=start_date,
        end=end_date,
        progress=False,
        threads=False,
        auto_adjust=True,
        actions=False
    )

    print(f"Raw data shape: {data.shape}")
    print(f"Raw data columns: {data.columns}")
    print(f"Raw data index: {data.index[:5]} ... {data.index[-5:]}")

    # Extract price data like the app does
    if isinstance(data.columns, pd.MultiIndex):
        if 'Adj Close' in data.columns.get_level_values(0):
            price_data = data['Adj Close']
        elif 'Close' in data.columns.get_level_values(0):
            price_data = data['Close']
        else:
            price_data = data.iloc[:, 0]
    else:
        if 'Adj Close' in data:
            price_data = data['Adj Close']
        elif 'Close' in data:
            price_data = data['Close']
        else:
            price_data = data.iloc[:, 0]

    print(f"\n2. Extracted price data:")
    print(f"   Type: {type(price_data)}")
    print(f"   Shape: {price_data.shape}")

    if isinstance(price_data, pd.Series):
        print(f"   Is Series: True")
        print(f"   Name: {price_data.name}")
        print(f"   Values: {price_data.values}")
    elif isinstance(price_data, pd.DataFrame):
        print(f"   Is DataFrame: True")
        print(f"   Columns: {price_data.columns.tolist()}")

    print(f"\n3. Price data details:")
    print(f"   Index: {price_data.index}")
    print(f"   Values: {price_data.values}")

    # Check for NaN values
    print(f"\n4. NaN analysis:")
    if isinstance(price_data, pd.Series):
        nan_count = price_data.isna().sum()
        print(f"   NaN count: {nan_count}")
        print(f"   Total values: {len(price_data)}")

        if price_data.notna().any():
            first_valid_idx = price_data[price_data.notna()].index[0]
            first_valid_price = price_data[price_data.notna()].iloc[0]
            print(f"   First valid price on {first_valid_idx}: {first_valid_price}")
        else:
            print("   No valid prices found")
    else:
        for col in price_data.columns:
            nan_count = price_data[col].isna().sum()
            print(f"   {col}: NaN count = {nan_count}")

    # Now simulate the portfolio analysis logic
    print(f"\n5. Simulating portfolio analysis logic:")

    # The issue might be in how we handle the data structure
    # When we have a single ticker, price_data might be a Series
    # Let's check how the app handles this

    initial_investment = 10000.0
    target_weights = [1.0]  # 100% in 0100.HK

    # Check initial price
    if isinstance(price_data, pd.Series):
        initial_price = price_data.iloc[0]
        print(f"   Initial price (Series.iloc[0]): {initial_price}")

        # Check if this is NaN
        if pd.isna(initial_price):
            print(f"   Initial price is NaN - ticker should be added to no_initial_price_tickers")
            no_initial_price_tickers = {'0100.HK'}
            holdings = 0.0
            cash_allocation = {'0100.HK': initial_investment}
        else:
            print(f"   Initial price is valid: {initial_price}")
            no_initial_price_tickers = set()
            holdings = target_weights[0] * initial_investment / initial_price
            cash_allocation = {'0100.HK': 0.0}
    else:
        # DataFrame case
        initial_price = price_data.iloc[0, 0]
        print(f"   Initial price (DataFrame.iloc[0, 0]): {initial_price}")

    print(f"\n6. Walking through each day:")
    for i, date in enumerate(price_data.index):
        if isinstance(price_data, pd.Series):
            current_price = price_data.iloc[i]
        else:
            current_price = price_data.iloc[i, 0]

        date_str = date.strftime('%Y-%m-%d')
        print(f"   Day {i+1} ({date_str}): price = {current_price}")

        # Check first price detection logic
        if i == 0:
            if pd.isna(current_price) or current_price == 0:
                print(f"     -> Initial price NaN/0, will be treated as cash")
            else:
                print(f"     -> Initial price valid, will invest immediately")

        # Check when price appears
        if i > 0 and pd.notna(current_price) and current_price > 0:
            prev_price = price_data.iloc[i-1] if isinstance(price_data, pd.Series) else price_data.iloc[i-1, 0]
            if pd.isna(prev_price) or prev_price == 0:
                print(f"     -> PRICE JUST APPEARED! (previous was NaN/0)")
                print(f"        This should trigger investment of cash allocation")

def test_with_other_ticker():
    """Test with AAPL to compare."""

    print("\n" + "=" * 60)
    print("Testing with AAPL for comparison")
    print("=" * 60)

    tickers = ['AAPL']
    start_date = '2025-04-03'
    end_date = '2026-04-03'

    data = yf.download(
        tickers,
        start=start_date,
        end=end_date,
        progress=False,
        threads=False,
        auto_adjust=True,
        actions=False
    )

    print(f"AAPL data shape: {data.shape}")

    # Extract price data
    if isinstance(data.columns, pd.MultiIndex):
        if 'Adj Close' in data.columns.get_level_values(0):
            price_data = data['Adj Close']
        elif 'Close' in data.columns.get_level_values(0):
            price_data = data['Close']
        else:
            price_data = data.iloc[:, 0]
    else:
        if 'Adj Close' in data:
            price_data = data['Adj Close']
        elif 'Close' in data:
            price_data = data['Close']
        else:
            price_data = data.iloc[:, 0]

    print(f"AAPL price data type: {type(price_data)}")
    print(f"AAPL price data shape: {price_data.shape}")
    print(f"AAPL first 5 prices: {price_data.iloc[:5].values if hasattr(price_data, 'iloc') else 'N/A'}")
    print(f"AAPL NaN count: {price_data.isna().sum() if hasattr(price_data, 'isna') else 'N/A'}")

if __name__ == '__main__':
    debug_0100_hk()
    test_with_other_ticker()