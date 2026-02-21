import yfinance as yf
import pandas as pd
import json
from datetime import datetime, timedelta
import os

def get_dow_data():
    ticker = "^DJI"
    start_date = "1896-05-26"
    yesterday = (datetime.now() - timedelta(1)).strftime('%Y-%m-%d')
    
    # Fetch data
    df = yf.download(ticker, start=start_date, end=yesterday, interval="1d")
    
    if df.empty:
        print("No data found. Note: yfinance historical data for ^DJI usually starts in the 1980s/90s.")
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Calculate percentage change
    df['Pct_Change'] = df['Close'].pct_change() * 100
    
    # Generate complete business day range to identify closures
    all_business_days = pd.bdate_range(start=df.index.min(), end=yesterday)
    df = df.reindex(all_business_days)
    
    market_data = {}

    for date, row in df.iterrows():
        year = str(date.year)
        date_str = date.strftime('%m-%d')
        
        if year not in market_data:
            market_data[year] = []
        
        val = row['Pct_Change']
        
        if pd.isna(val):
            entry = {"date": date_str, "move": "CLOSED"}
        else:
            entry = {"date": date_str, "move": round(float(val), 4)}
            
        market_data[year].append(entry)

    # Export to JSON files
    for year, data in market_data.items():
        filename = f"{year}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
    
    print(f"Processed {len(market_data)} years of data.")

if __name__ == "__main__":
    get_dow_data()