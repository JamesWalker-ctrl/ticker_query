##################################
## ticker_query.py
##  Script to fetch ticker data from Yahoo! finance
##  - Calculates 55EMA & 200EMA (exponential moving average) for individual tickers
##  - Generates JSON output for use by trading applications
##  Dependency on yahoo! finance api
##  Usage:
##    python3 ticker_query.py AAPL
##  Authored by, james_walker2@me.com

import argparse
import yfinance as yf

# List of ticker symbols compatible with TradingView
##ticker_symbols = ["AAPL", "MSFT", "NFLX", "TSLA"]  # Example symbols, modify as needed
##ticker_symbols = ["AAPL", "NFLX"]  # Example symbols, modify as needed

# Generate alert payload
def generate_alert_json(ticker, trend, ema200_buy, ema55_buy):
    # List of substrings to insert
    substrings = ["Trend", "EMA55"]
    trend_action = "buy" if trend else "sell"
    ema200_action = "buy" if ema200_buy else "sell"
    ema55_action = "buy" if ema55_buy else "sell"
    # Loop through the substrings and generate the text
    for substring in substrings:
        # Insert the substring into the text
        output_text = f"""
{{
  "alert_name": "{substring}",
  "ticker": "{ticker}",
  "action": "{{{{strategy.order.action}}}}",
  "price": "{{{{close}}}}",
  "time": "{{{{timenow}}}}",
  "trend_action" : "{trend_action}",
  "ema200_action" : "{ema200_action}",
  "ema55_action" : "{ema55_action}",
}}
"""
        print(output_text)


# Define simplified EMA calculation
def calculate_ema(prices, period):
    if len(prices) < period:
        raise ValueError(f"Not enough data to calculate EMA{period}")
    multiplier = 2 / (period + 1)
    ema = prices[0]  # Start with the first price
    for price in prices[1:]:
        ema = (price - ema) * multiplier + ema
    return ema

# Function to fetch EMA values for a given ticker
def fetch_ema_values(ticker):
    # Fetch historical data for the ticker
    data = yf.download(ticker, period="1y", interval="1d", auto_adjust=True)

    # Debug the fetched data
    if data.empty:
        raise ValueError(f"No data available for {ticker}")
    ##print(data.head())  # Prints the first few rows
    ##print(data.columns)  # Lists all available columns

    # Extract adjusted closing prices
    closing_prices = data.loc[:, ("Close", ticker)].tolist()

    # Calculate latest EMA200
    try:
        latest_ema200 = calculate_ema(closing_prices[-200:], 200)
        print(f"Latest EMA200 for {ticker}: {latest_ema200:.2f}")
        latest_ema55 = calculate_ema(closing_prices[-55:], 55)
        print(f"Latest EMA55 for {ticker}: {latest_ema55:.2f}")
        # Get the most recent closing price
        current_price = closing_prices[-1]  # Last value in the list
        print(f"Current Price for {ticker}: {current_price:.2f}")

        # Compare the current price with EMA200
        if current_price >= latest_ema200:
            print(f"The current price is ABOVE or equal the EMA200.")
        else:
            print(f"The current price is BELOW the EMA200.")

        if current_price >= latest_ema55:
            print(f"The current price is ABOVE or equal the EMA55.")
        else:
            print(f"The current price is BELOW the EMA55.")
        # return results to caller
        return latest_ema200, latest_ema55, current_price

    except ValueError as e:
        print(f"Error: {e}")

# Main function
def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Fetch ticker data and calculate EMA.")
    parser.add_argument("ticker", type=str, help="Ticker symbol (e.g., AAPL, MSFT)")
    ##parser.add_argument("trend", type=int, help="Trending (1 or 0)")

    # Parse the command-line arguments
    args = parser.parse_args()

    # Fetch historical data
    ticker = args.ticker
    trend = 1 ##args.trend
    try:
        ema200, ema55, price = fetch_ema_values(ticker)
        print(f"Ticker: {ticker} | EMA200: {ema200:.2f} | EMA55: {ema55:.2f}")
        generate_alert_json(ticker, trend, (price>=ema200), (price>=ema55));
    except ValueError as e:
        print(f"Error fetching data for {ticker}: {e}")
    except Exception as e:
        print(f"Unexpected error for {ticker}: {e}")

# Entry point
if __name__ == "__main__":
    main()
