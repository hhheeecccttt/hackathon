import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def get_dow_data():
    ticker = "^DJI"
    # yfinance typically provides DJI data starting from 1992-01-02
    start_date = "1896-05-26"
    yesterday = (datetime.now() - timedelta(1)).strftime('%Y-%m-%d')
    
    # Fetch historical daily data
    df = yf.download(ticker, start=start_date, end=yesterday, interval="1d")
    
    if df.empty:
        print("No data found.")
        return

    # Flatten MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Calculate daily percentage change: ((Price_t / Price_t-1) - 1) * 100
    # Note: The first entry will be NaN because there is no t-1 for the start date
    df['Pct_Change'] = df['Close'].pct_change() * 100
    
    # Extract the percentage change column and drop NaN values (closures and first entry)
    price_movements = df['Pct_Change'].dropna()

    # Save to a text file
    with open("dow_movements.txt", "w") as f:
        for move in price_movements:
            # Format to 4 decimal places for consistency
            f.write(f"{move:.4f}\n")
    
    print(f"Processed {len(price_movements)} days of movement data.")

if __name__ == "__main__":
    get_dow_data()