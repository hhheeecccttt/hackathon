import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def get_dow_data():
    ticker = "^IXIC"
    start_date = "1896-05-26"
    yesterday = (datetime.now() - timedelta(1)).strftime('%Y-%m-%d')
    
    df = yf.download(ticker, start=start_date, end=yesterday, interval="1d")
    
    if df.empty:
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    returns = df['Close'].pct_change().dropna()
    multipliers = 1 + returns

    #Save to text file
    with open('nasdaq_data.txt', 'w') as f:
        for val in multipliers:
            f.write(f"{val:.6f}\n")
    
    print(f"Processed {len(multipliers)} data points to data.txt")

if __name__ == "__main__":
    get_dow_data()