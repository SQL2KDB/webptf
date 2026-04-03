from flask import Flask, render_template, request, jsonify
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import time
import sys

app = Flask(__name__)

# Check yfinance version and warn if outdated
try:
    yf_version = yf.__version__
    print(f"yfinance version: {yf_version}")

    # Parse version for comparison
    major, minor, patch = map(int, yf_version.split('.'))

    # Warn if version is too old (0.2.38 has known issues)
    if major == 0 and minor <= 2:
        print(f"WARNING: Using yfinance {yf_version} which may have issues with Yahoo Finance API.")
        print("Consider upgrading to yfinance >= 1.0.0 by running: pip install yfinance --upgrade")
        print("Or ensure you're using the virtual environment (venv) with yfinance 1.2.0")

except (AttributeError, ValueError) as e:
    print(f"Warning: Could not determine yfinance version: {e}")

# Default assets - only UPRO and TMF
DEFAULT_ASSETS = {
    'UPRO': 'ProShares UltraPro S&P500',
    'TMF': 'Direxion Daily 20+ Year Treasury Bull 3X Shares'
}

@app.route('/')
def index():
    """Portfolio analysis dashboard."""
    from datetime import datetime, timedelta
    now = datetime.now()
    # Set default end date to today, start date to 1 year ago
    return render_template('index.html', assets=DEFAULT_ASSETS, now=now, timedelta=timedelta)

@app.route('/test-yahoo')
def test_yahoo():
    """Test endpoint to check Yahoo Finance API."""
    try:
        # Test with a simple request
        test_ticker = request.args.get('ticker', 'AAPL')
        start_date = request.args.get('start', '2025-01-01')
        end_date = request.args.get('end', '2025-01-15')

        print(f"Testing Yahoo Finance with {test_ticker} from {start_date} to {end_date}...")

        # Direct Yahoo Finance call (no cache)
        data = yf.download(
            test_ticker,
            start=start_date,
            end=end_date,
            progress=False,
            auto_adjust=True,
            threads=False,
            actions=False
        )

        if data.empty:
            return jsonify({
                'status': 'error',
                'message': 'Yahoo Finance returned empty data',
                'data_shape': str(data.shape)
            })

        # Extract adjusted close prices
        if 'Adj Close' in data:
            prices = data['Adj Close']
        elif 'Close' in data:
            prices = data['Close']
        else:
            prices = data.iloc[:, 0]  # Use first column

        # Ensure we have a Series
        if isinstance(prices, pd.DataFrame):
            prices = prices.iloc[:, 0]

        sample_prices = prices.head(3).tolist() if hasattr(prices, 'tolist') else list(prices.head(3))

        return jsonify({
            'status': 'success',
            'message': f'Yahoo Finance API is working for {test_ticker}',
            'data_shape': str(data.shape),
            'sample_dates': list(data.index[:3].strftime('%Y-%m-%d')) if len(data) > 0 else [],
            'sample_prices': sample_prices
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Yahoo Finance API error: {str(e)}',
            'error_type': type(e).__name__
        })

@app.route('/test-upro-tmf')
def test_upro_tmf():
    """Test endpoint specifically for UPRO and TMF - the default assets."""
    try:
        tickers = ['UPRO', 'TMF']
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)  # 30 days for quicker test

        print(f"Testing Yahoo Finance with {tickers} from {start_date} to {end_date}...")

        # Direct Yahoo Finance call (no cache)
        data = yf.download(
            tickers,
            start=start_date,
            end=end_date,
            progress=False,
            auto_adjust=True,
            threads=False,
            actions=False
        )

        # Prepare response
        response = {
            'status': 'success',
            'message': f'Yahoo Finance API test for {tickers}',
            'data_shape': str(data.shape),
            'tickers': tickers,
            'date_range': {
                'start': start_date.strftime('%Y-%m-%d'),
                'end': end_date.strftime('%Y-%m-%d')
            },
            'sample_data': {}
        }

        # Add sample data for each ticker
        for ticker in tickers:
            try:
                # Extract price data for this ticker
                # Handle MultiIndex columns (multiple tickers)
                if isinstance(data.columns, pd.MultiIndex):
                    if 'Adj Close' in data.columns.get_level_values(0):
                        price_data = data['Adj Close']
                    elif 'Close' in data.columns.get_level_values(0):
                        price_data = data['Close']
                    else:
                        price_data = data.iloc[:, 0]

                    # Extract specific ticker column
                    if ticker in price_data.columns:
                        price_series = price_data[ticker].dropna()
                    else:
                        # Fallback to first column
                        price_series = price_data.iloc[:, 0].dropna()
                else:
                    # Single ticker case (shouldn't happen here but handle it)
                    if 'Adj Close' in data:
                        price_data = data['Adj Close']
                    elif 'Close' in data:
                        price_data = data['Close']
                    else:
                        price_data = data.iloc[:, 0]

                    price_series = price_data.dropna()

                if len(price_series) > 0:
                    first_price = float(price_series.iloc[0])
                    last_price = float(price_series.iloc[-1])
                    num_days = len(price_series)
                else:
                    first_price = 0.0
                    last_price = 0.0
                    num_days = 0
                    print(f"Warning: Ticker {ticker} has no price data")

                response['sample_data'][ticker] = {
                    'first_date': price_series.index[0].strftime('%Y-%m-%d') if len(price_series) > 0 else 'N/A',
                    'last_date': price_series.index[-1].strftime('%Y-%m-%d') if len(price_series) > 0 else 'N/A',
                    'first_price': first_price,
                    'last_price': last_price,
                    'num_days': num_days
                }
            except Exception as price_error:
                print(f"Error extracting prices for {ticker}: {price_error}")
                response['sample_data'][ticker] = {
                    'first_date': 'N/A',
                    'last_date': 'N/A',
                    'first_price': 0.0,
                    'last_price': 0.0,
                    'num_days': 0
                }

        return jsonify(response)

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Yahoo Finance API error for UPRO/TMF: {str(e)}',
            'error_type': type(e).__name__
        })

@app.route('/search-assets', methods=['GET'])
def search_assets():
    """Search for assets using Yahoo Finance API (server-side proxy to avoid CORS)."""
    try:
        query = request.args.get('q', '').strip()

        if not query or len(query) < 2:
            return jsonify({'results': []})

        print(f"Searching for assets with query: '{query}'")

        # Use yfinance's Ticker search functionality
        import yfinance as yf

        # Try to search using yfinance's Ticker
        ticker = yf.Ticker(query)

        # Get basic info if available
        info = ticker.info

        results = []

        # If we got valid info, add it as a result
        if info and 'symbol' in info:
            symbol = info.get('symbol', query.upper())
            name = info.get('longName') or info.get('shortName') or info.get('name') or symbol

            results.append({
                'ticker': symbol,
                'name': name,
                'exchange': info.get('exchange', ''),
                'type': info.get('quoteType', '')
            })
            print(f"Found direct match: {symbol} - {name}")

        # Also try to search more broadly using yfinance's search
        try:
            # yfinance doesn't have a direct search method, but we can try to download
            # a small amount of data to see if it exists
            data = yf.download(
                query,
                period='1d',
                progress=False,
                auto_adjust=True,
                threads=False,
                actions=False
            )

            if not data.empty:
                # If we got data but no info from ticker.info, create a result
                if not results:
                    results.append({
                        'ticker': query.upper(),
                        'name': query.upper(),
                        'exchange': '',
                        'type': 'EQUITY'
                    })
                    print(f"Found via data download: {query.upper()}")
        except Exception as download_error:
            print(f"Download test failed for {query}: {download_error}")

        # If we still have no results, try a fuzzy search approach
        if not results:
            # Common ticker patterns to try
            common_suffixes = ['.HK', '.TO', '.L', '.PA', '.DE', '.F', '.AS', '.BR', '.V', '.AX']

            for suffix in common_suffixes:
                if not query.endswith(suffix):
                    test_ticker = query + suffix
                    try:
                        ticker_test = yf.Ticker(test_ticker)
                        info_test = ticker_test.info

                        if info_test and 'symbol' in info_test:
                            symbol = info_test.get('symbol', test_ticker)
                            name = info_test.get('longName') or info_test.get('shortName') or info_test.get('name') or symbol

                            results.append({
                                'ticker': symbol,
                                'name': name,
                                'exchange': info_test.get('exchange', ''),
                                'type': info_test.get('quoteType', '')
                            })
                            print(f"Found with suffix {suffix}: {symbol} - {name}")
                            break
                    except Exception as suffix_error:
                        continue

        print(f"Search results for '{query}': {len(results)} results")
        return jsonify({'results': results})

    except Exception as e:
        print(f"Error in search_assets: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'results': [], 'error': str(e)}), 500


@app.route('/verify-ticker', methods=['GET'])
def verify_ticker():
    """Verify if a ticker exists using Yahoo Finance API."""
    try:
        ticker = request.args.get('ticker', '').strip().upper()

        if not ticker:
            return jsonify({'valid': False, 'message': 'No ticker provided'}), 400

        print(f"Verifying ticker: '{ticker}'")

        # Use yfinance to check if ticker exists
        ticker_obj = yf.Ticker(ticker)
        info = ticker_obj.info

        if info and 'symbol' in info:
            symbol = info.get('symbol', ticker)
            name = info.get('longName') or info.get('shortName') or info.get('name') or symbol

            return jsonify({
                'valid': True,
                'ticker': symbol,
                'name': name,
                'exchange': info.get('exchange', ''),
                'currency': info.get('currency', 'USD')
            })
        else:
            # Try to download a small amount of data as fallback
            try:
                data = yf.download(
                    ticker,
                    period='1d',
                    progress=False,
                    auto_adjust=True,
                    threads=False,
                    actions=False
                )

                if not data.empty:
                    return jsonify({
                        'valid': True,
                        'ticker': ticker,
                        'name': ticker,
                        'exchange': '',
                        'currency': 'USD'
                    })
            except Exception as download_error:
                print(f"Download test failed for {ticker}: {download_error}")

            return jsonify({'valid': False, 'message': 'Ticker not found'})

    except Exception as e:
        print(f"Error in verify_ticker: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'valid': False, 'message': str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze_portfolio():
    """Analyze portfolio performance based on user inputs."""
    try:
        data = request.get_json()

        # Get portfolio configuration
        portfolio = data.get('portfolio', {})
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        rebalance_freq = data.get('rebalance_freq', 'monthly')
        initial_investment = float(data.get('initial_investment', 10000))

        # Validate inputs
        if not portfolio or not start_date or not end_date:
            return jsonify({'error': 'Missing required parameters'}), 400

        # Convert dates
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)

        # Get tickers and weights
        tickers = list(portfolio.keys())
        weights = [float(portfolio[ticker]) / 100 for ticker in tickers]  # Convert percentages to decimals

        print(f"Analyzing portfolio with {tickers} from {start} to {end}")

        # Download historical data directly from Yahoo Finance
        max_retries = 3
        price_data = pd.DataFrame()

        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    time.sleep(2 ** attempt)  # Exponential backoff

                print(f"Downloading data from Yahoo Finance (attempt {attempt + 1})...")
                data = yf.download(
                    tickers,
                    start=start,
                    end=end,
                    progress=False,
                    threads=False,
                    auto_adjust=True,
                    actions=False
                )

                if data.empty:
                    print(f"Yahoo Finance returned empty data, retrying...")
                    continue

                # Extract adjusted close prices
                # Handle both single ticker and multiple ticker cases
                if isinstance(data.columns, pd.MultiIndex):
                    # For MultiIndex columns, check if 'Adj Close' exists at level 0
                    if 'Adj Close' in data.columns.get_level_values(0):
                        price_data = data['Adj Close']
                    elif 'Close' in data.columns.get_level_values(0):
                        price_data = data['Close']
                    else:
                        # Fallback to first column
                        price_data = data.iloc[:, 0]
                else:
                    # Single ticker case
                    if 'Adj Close' in data:
                        price_data = data['Adj Close']
                    elif 'Close' in data:
                        price_data = data['Close']
                    else:
                        # Fallback to first column
                        price_data = data.iloc[:, 0]

                print(f"Successfully downloaded data: shape={price_data.shape}")
                if not price_data.empty:
                    print(f"price_data columns: {price_data.columns}")
                    print(f"price_data dtypes: {price_data.dtypes}")
                    print(f"price_data head:\n{price_data.head()}")
                break

            except Exception as e:
                print(f"Yahoo Finance download attempt {attempt + 1} failed: {e}")
                import traceback
                traceback.print_exc()
                if attempt == max_retries - 1:
                    print("All download attempts failed")

        # If still no data after retries, return error
        # Check if price_data is empty or all NaN
        is_all_nan = False
        if not price_data.empty:
            if isinstance(price_data, pd.DataFrame):
                is_all_nan = price_data.isna().all().all()
            else:
                # For Series
                is_all_nan = price_data.isna().all()

        if price_data.empty or is_all_nan:
            print(f"No price data available for {tickers} - treating as 100% cash portfolio")

            # Create a cash-only portfolio with constant value
            # Generate date range for the analysis period
            date_range = pd.date_range(start=start_date, end=end_date, freq='B')  # Business days
            portfolio_values = [initial_investment] * len(date_range)

            # Calculate metrics for cash portfolio (0% returns)
            total_return = 0.0
            annualized_return = 0.0
            volatility = 0.0
            sharpe_ratio = 0.0

            # Current weights: 100% cash
            current_weights = {'CASH': 100.0}

            # Rebalance dates: none for cash portfolio
            rebalance_dates = []

            return jsonify({
                'values': portfolio_values,
                'dates': [d.strftime('%Y-%m-%d') for d in date_range],
                'metrics': {
                    'total_return': total_return,
                    'annualized_return': annualized_return,
                    'volatility': volatility,
                    'sharpe_ratio': sharpe_ratio
                },
                'current_weights': current_weights,
                'rebalance_dates': rebalance_dates,
                'message': f'Tickers {tickers} have no price data for the selected period. Portfolio treated as 100% cash.'
            }), 200

        # Clean data: forward fill missing values, then backward fill
        price_data = price_data.ffill().bfill()

        # Check if we have enough data to calculate returns (need at least 2 data points)
        if len(price_data) < 2:
            print(f"Insufficient price data for {tickers} (only {len(price_data)} data points) - treating as cash portfolio")

            # Create a cash-only portfolio with constant value
            date_range = pd.date_range(start=start_date, end=end_date, freq='B')  # Business days
            portfolio_values = [initial_investment] * len(date_range)

            total_return = 0.0
            annualized_return = 0.0
            volatility = 0.0
            sharpe_ratio = 0.0
            current_weights = {'CASH': 100.0}
            rebalance_dates = []

            return jsonify({
                'values': portfolio_values,
                'dates': [d.strftime('%Y-%m-%d') for d in date_range],
                'metrics': {
                    'total_return': total_return,
                    'annualized_return': annualized_return,
                    'volatility': volatility,
                    'sharpe_ratio': sharpe_ratio
                },
                'current_weights': current_weights,
                'rebalance_dates': rebalance_dates,
                'message': f'Tickers {tickers} have insufficient price data (only {len(price_data)} data point(s)). Portfolio treated as 100% cash.'
            }), 200

        # Calculate daily returns
        returns = price_data.pct_change().dropna()

        # Calculate rebalance dates (trading days only)
        rebalance_dates = []
        if rebalance_freq != 'none':
            freq_map = {
                'weekly': 'W',
                'monthly': 'MS',
                'quarterly': 'QS'
            }
            freq = freq_map.get(rebalance_freq, 'MS')
            # Generate rebalance dates and filter to trading days present in price_data
            rebalance_date_objs = pd.date_range(start=start, end=end, freq=freq)
            print(f"Generated rebalance dates ({rebalance_freq}, freq={freq}): {[d.strftime('%Y-%m-%d') for d in rebalance_date_objs]}")
            print(f"Price data index: {[d.strftime('%Y-%m-%d') for d in price_data.index]}")
            rebalance_dates = []
            for d in rebalance_date_objs:
                # Find the next trading day on or after the rebalance date
                # Get dates in price_data index that are >= the target date
                mask = price_data.index >= d.normalize()
                if mask.any():
                    # Get the first trading day on or after the target date
                    next_trading_day = price_data.index[mask][0]
                    date_str = next_trading_day.strftime('%Y-%m-%d')
                    if date_str not in rebalance_dates:
                        rebalance_dates.append(date_str)
            print(f"Filtered rebalance dates: {rebalance_dates}")
            # Ensure first day is always a rebalance (initial allocation)
            first_date_str = price_data.index[0].strftime('%Y-%m-%d')
            if first_date_str not in rebalance_dates:
                rebalance_dates.insert(0, first_date_str)
            print(f"Final rebalance dates: {rebalance_dates}")

        # Calculate portfolio value with rebalancing
        portfolio_values = []
        portfolio_dates = []

        # Initialize holdings based on target weights
        target_weights = np.array(weights)

        # Check for zero or NaN values in initial prices
        initial_prices = price_data.iloc[0]
        if isinstance(initial_prices, pd.Series):
            # For multiple tickers
            zero_or_nan_mask = (initial_prices == 0) | initial_prices.isna()
        else:
            # For single ticker (scalar)
            zero_or_nan_mask = (initial_prices == 0) or pd.isna(initial_prices)

        # Track which tickers have no initial price (will be treated as cash)
        no_initial_price_tickers = set()

        if zero_or_nan_mask.any() if hasattr(zero_or_nan_mask, 'any') else zero_or_nan_mask:
            # Find the first non-zero, non-NaN price for each ticker
            if isinstance(price_data, pd.DataFrame):
                # Multiple tickers
                valid_prices = price_data.apply(lambda col: col[col != 0].dropna().iloc[0] if not col[col != 0].dropna().empty else np.nan)
            else:
                # Single ticker (Series)
                non_zero_prices = price_data[price_data != 0].dropna()
                if not non_zero_prices.empty:
                    valid_prices = non_zero_prices.iloc[0]
                else:
                    valid_prices = np.nan

            # Identify tickers with no valid price at the beginning
            if isinstance(valid_prices, pd.Series):
                for i, (ticker, price) in enumerate(valid_prices.items()):
                    if pd.isna(price):
                        no_initial_price_tickers.add(ticker)
                        print(f"Ticker {ticker} has no initial price - will be treated as cash until price appears")
            elif pd.isna(valid_prices):
                no_initial_price_tickers.add(tickers[0])
                print(f"Ticker {tickers[0]} has no initial price - will be treated as cash until price appears")

            # Use the first valid price for each ticker (or NaN if none)
            initial_prices = valid_prices

        # Calculate holdings - for tickers with no initial price, holdings will be 0 (cash)
        # We need to handle division by NaN/0
        if isinstance(initial_prices, pd.Series):
            # For multiple tickers
            holdings = pd.Series(index=tickers, dtype=float)
            for i, ticker in enumerate(tickers):
                if ticker in no_initial_price_tickers:
                    holdings[ticker] = 0.0  # No holdings initially (cash)
                else:
                    holdings[ticker] = target_weights[i] * initial_investment / initial_prices[ticker]
        else:
            # Single ticker
            if tickers[0] in no_initial_price_tickers:
                holdings = 0.0  # No holdings initially (cash)
            else:
                holdings = target_weights * initial_investment / initial_prices

        # Track cash allocation for tickers with no price
        # Cash is the portion of the portfolio that hasn't been invested yet
        cash_allocation = pd.Series(index=tickers, dtype=float)
        for i, ticker in enumerate(tickers):
            if ticker in no_initial_price_tickers:
                cash_allocation[ticker] = target_weights[i] * initial_investment
            else:
                cash_allocation[ticker] = 0.0

        for i, date in enumerate(price_data.index):
            # Get current prices
            current_prices = price_data.iloc[i]

            # Initialize should_rebalance for this iteration
            should_rebalance = False

            # Calculate current portfolio value
            # Portfolio value = cash + holdings * price
            if isinstance(current_prices, pd.Series):
                # For multiple tickers
                value_contributions = pd.Series(index=tickers, dtype=float)
                for ticker in tickers:
                    price = current_prices[ticker]
                    if pd.isna(price) or price == 0:
                        # NaN or zero price means this ticker's allocation is still in cash
                        value_contributions[ticker] = cash_allocation[ticker]
                    else:
                        value_contributions[ticker] = holdings[ticker] * price
                current_value = value_contributions.sum()
            else:
                # Single ticker
                if pd.isna(current_prices) or current_prices == 0:
                    # All cash
                    current_value = cash_allocation[tickers[0]]
                else:
                    current_value = holdings * current_prices

            portfolio_values.append(current_value)

            # Check if any ticker that previously had no price now has a price
            # This handles the case where a ticker starts trading during the analysis period
            if isinstance(current_prices, pd.Series):
                for ticker in tickers:
                    price = current_prices[ticker]
                    # If ticker previously had no price (cash allocation) and now has a valid price
                    if (pd.notna(price) and price > 0) and ticker in no_initial_price_tickers:
                        # This ticker now has a price for the first time
                        # We should invest the cash allocation into this ticker
                        print(f"Ticker {ticker} now has price {price} for the first time on {date_str}")
                        print(f"  Cash allocation for {ticker}: {cash_allocation[ticker]}")
                        # Mark that it no longer needs special handling
                        no_initial_price_tickers.remove(ticker)
                        # Trigger reallocation for this ticker
                        should_rebalance = True
            else:
                # Single ticker case
                if (pd.notna(current_prices) and current_prices > 0) and tickers[0] in no_initial_price_tickers:
                    print(f"Ticker {tickers[0]} now has price {current_prices} for the first time on {date_str}")
                    print(f"  Cash allocation for {tickers[0]}: {cash_allocation[tickers[0]]}")
                    no_initial_price_tickers.remove(tickers[0])
                    should_rebalance = True

            # Check if we need to rebalance (on rebalance dates, but not on last day)
            date_str = date.strftime('%Y-%m-%d')
            if not should_rebalance:  # Only check if not already triggered by first price
                if rebalance_freq != 'none' and date_str in rebalance_dates:
                    should_rebalance = True
                elif i == 0:
                    # First day: initial allocation (always rebalance)
                    should_rebalance = True

            if should_rebalance:
                # Rebalance: reset holdings to target weights based on current portfolio value
                # Check for zero or NaN prices before division
                has_invalid_price = False
                if isinstance(current_prices, pd.Series):
                    has_invalid_price = ((current_prices == 0) | current_prices.isna()).any()
                else:
                    # Scalar case
                    has_invalid_price = (current_prices == 0) or pd.isna(current_prices)

                if has_invalid_price:
                    # Find the most recent non-zero, non-NaN price for each ticker
                    if isinstance(price_data, pd.DataFrame):
                        # Multiple tickers
                        valid_prices = price_data.iloc[:i+1].apply(lambda col: col[(col != 0) & ~col.isna()].iloc[-1] if not col[(col != 0) & ~col.isna()].empty else np.nan)
                    else:
                        # Single ticker (Series)
                        valid_mask = (price_data.iloc[:i+1] != 0) & ~price_data.iloc[:i+1].isna()
                        valid_prices_series = price_data.iloc[:i+1][valid_mask]
                        if not valid_prices_series.empty:
                            valid_prices = valid_prices_series.iloc[-1]
                        else:
                            valid_prices = np.nan

                    # Use the most recent valid price (or NaN if none)
                    current_prices = valid_prices

                # Calculate new holdings and cash allocation
                # When a ticker has no price, keep its allocation in cash
                # When a ticker has a price, invest according to target weight
                if isinstance(current_prices, pd.Series):
                    # For multiple tickers
                    new_holdings = pd.Series(index=tickers, dtype=float)
                    new_cash_allocation = pd.Series(index=tickers, dtype=float)

                    for j, ticker in enumerate(tickers):
                        price = current_prices[ticker]
                        if pd.isna(price) or price == 0:
                            # NaN or zero price means keep allocation in cash
                            new_holdings[ticker] = 0.0
                            new_cash_allocation[ticker] = target_weights[j] * current_value
                        else:
                            # Has price - invest according to target weight
                            new_holdings[ticker] = target_weights[j] * current_value / price
                            new_cash_allocation[ticker] = 0.0

                    holdings = new_holdings
                    cash_allocation = new_cash_allocation
                else:
                    # Single ticker
                    if pd.isna(current_prices) or current_prices == 0:
                        # All cash
                        holdings = 0.0
                        cash_allocation = pd.Series({tickers[0]: current_value})
                    else:
                        # Invest according to target weight
                        holdings = target_weights * current_value / current_prices
                        cash_allocation = pd.Series({tickers[0]: 0.0})

        # Calculate metrics from portfolio values
        portfolio_values_series = pd.Series(portfolio_values, index=price_data.index)
        daily_returns = portfolio_values_series.pct_change().dropna()

        total_return = (portfolio_values[-1] / initial_investment - 1) * 100

        # Check if we have enough data for annualized return calculation
        if len(daily_returns) == 0:
            annualized_return = total_return  # Can't annualize with no returns data
            volatility = 0
        else:
            annualized_return = ((1 + total_return / 100) ** (252 / len(daily_returns)) - 1) * 100
            volatility = daily_returns.std() * np.sqrt(252) * 100

        sharpe_ratio = (annualized_return / 100) / (volatility / 100) if volatility > 0 else 0

        # Calculate current weights based on latest holdings and cash allocation
        current_prices = price_data.iloc[-1]

        # Calculate current values: cash + holdings * price
        if isinstance(current_prices, pd.Series):
            # For multiple tickers
            current_values = pd.Series(index=tickers, dtype=float)
            for ticker in tickers:
                price = current_prices[ticker]
                if pd.isna(price) or price == 0:
                    # Value is cash allocation
                    current_values[ticker] = cash_allocation[ticker]
                else:
                    # Value is holdings * price
                    current_values[ticker] = holdings[ticker] * price
        else:
            # Single ticker
            if pd.isna(current_prices) or current_prices == 0:
                # All cash
                current_values = cash_allocation[tickers[0]]
            else:
                current_values = holdings * current_prices

        # Check if total portfolio value is zero
        total_value = current_values.sum() if hasattr(current_values, 'sum') else current_values
        if total_value == 0:
            # If total value is zero, use target weights as fallback
            current_weights = pd.Series(target_weights * 100, index=tickers)
        else:
            if isinstance(current_values, pd.Series):
                current_weights = (current_values / total_value * 100).round(1)
            else:
                # Single ticker - weight is 100% if we have value, 0% if cash
                current_weights = pd.Series([100.0] if total_value > 0 else [0.0], index=tickers)

        current_weights_dict = {ticker: float(current_weights.iloc[i]) for i, ticker in enumerate(tickers)}

        # Prepare response
        response = {
            'dates': price_data.index.strftime('%Y-%m-%d').tolist(),
            'values': [round(v, 2) for v in portfolio_values],
            'metrics': {
                'total_return': round(total_return, 2),
                'annualized_return': round(annualized_return, 2),
                'volatility': round(volatility, 2),
                'sharpe_ratio': round(sharpe_ratio, 2)
            },
            'current_weights': current_weights_dict,
            'rebalance_dates': rebalance_dates
        }

        return jsonify(response)

    except Exception as e:
        print(f"Error in analyze_portfolio: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
