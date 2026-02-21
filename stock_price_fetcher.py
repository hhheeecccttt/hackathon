import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def get_dow_data():
    ticker = "^DJI"
    start_date = "1896-05-26"
    yesterday = (datetime.now() - timedelta(1)).strftime('%Y-%m-%d')
    
    # Fetch data
    df = yf.download(ticker, start=start_date, end=yesterday, interval="1d")
    
    if df.empty:
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Calculate multiplier (1 + pct_change) to match your move2 format
    # Using 1 + change converts -0.04 to 0.96
    returns = df['Close'].pct_change().dropna()
    multipliers = 1 + returns

    # Save to text file
    with open('data.txt', 'w') as f:
        for val in multipliers:
            # Writes only the numerical multiplier per line
            f.write(f"{val:.6f}\n")
    
    print(f"Processed {len(multipliers)} data points to data.txt")

if __name__ == "__main__":
    get_dow_data()