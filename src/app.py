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
            print(f"Failed to download data for {tickers} after {max_retries} attempts")
            print(f"price_data empty: {price_data.empty}")
            print(f"price_data type: {type(price_data)}")
            if not price_data.empty:
                print(f"price_data shape: {price_data.shape}")
                print(f"price_data columns: {price_data.columns if hasattr(price_data, 'columns') else 'N/A'}")
                print(f"price_data isna all: {is_all_nan}")
                print(f"price_data head:\n{price_data.head()}")

            # Provide more specific error message
            error_msg = f'Failed to download price data for tickers: {tickers}. '
            error_msg += 'Possible causes:\n'
            error_msg += '1. Invalid ticker symbol(s)\n'
            error_msg += '2. Date range with no trading days (weekends/holidays)\n'
            error_msg += '3. Yahoo Finance API issues (try again later)\n'
            error_msg += '4. Using outdated yfinance library\n'
            error_msg += f'   Current yfinance version: {yf.__version__}\n'
            error_msg += '   Try: pip install yfinance --upgrade\n'
            error_msg += '   Or use virtual environment: source venv/bin/activate'

            print(error_msg)
            return jsonify({
                'error': error_msg.replace('\n', ' ')  # Single line for JSON
            }), 500

        # Clean data: forward fill missing values, then backward fill
        price_data = price_data.ffill().bfill()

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
        holdings = target_weights * initial_investment / price_data.iloc[0]

        for i, date in enumerate(price_data.index):
            # Get current prices
            current_prices = price_data.iloc[i]

            # Calculate current portfolio value
            current_value = (holdings * current_prices).sum()
            portfolio_values.append(current_value)

            # Check if we need to rebalance (on rebalance dates, but not on last day)
            date_str = date.strftime('%Y-%m-%d')
            should_rebalance = False
            if rebalance_freq != 'none' and date_str in rebalance_dates:
                should_rebalance = True
            elif i == 0:
                # First day: initial allocation (always rebalance)
                should_rebalance = True

            if should_rebalance:
                # Rebalance: reset holdings to target weights based on current portfolio value
                holdings = target_weights * current_value / current_prices

        # Calculate metrics from portfolio values
        portfolio_values_series = pd.Series(portfolio_values, index=price_data.index)
        daily_returns = portfolio_values_series.pct_change().dropna()

        total_return = (portfolio_values[-1] / initial_investment - 1) * 100
        annualized_return = ((1 + total_return / 100) ** (252 / len(daily_returns)) - 1) * 100
        volatility = daily_returns.std() * np.sqrt(252) * 100
        sharpe_ratio = (annualized_return / 100) / (volatility / 100) if volatility > 0 else 0

        # Calculate current weights based on latest holdings
        current_prices = price_data.iloc[-1]
        current_values = holdings * current_prices
        current_weights = (current_values / current_values.sum() * 100).round(1)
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
