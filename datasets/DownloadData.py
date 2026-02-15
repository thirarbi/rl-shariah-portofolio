import yfinance as yf
import pandas as pd
import os

def download_ticker_data(tickers, destination_folder=".", period="5y"):
    """
    Downloads the last 5 years of daily data for specified tickers 
    and saves them as CSV files in the CURRENT folder (or specified destination).
    """
    # 1. Ensure the directory exists (if not current dir)
    if destination_folder != "." and not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        print(f"Created directory: {destination_folder}")
    
    print(f"Saving data to: {os.path.abspath(destination_folder)}")
    
    for ticker in tickers:
        # 2. Handle Indonesia Ticker Suffix (.JK)
        # S&P 500 tickers are standard, IDX needs .JK
        yfinance_ticker = ticker
        if ticker in ["PGAS", "AALI", "BBRI"]: 
            yfinance_ticker = f"{ticker}.JK"
            
        print(f"\nProcessing {ticker} ({yfinance_ticker})...")
        
        try:
            # 3. Download data
            # auto_adjust=False is CRITICAL to get 'Adj Close' separate from 'Close'
            df = yf.download(yfinance_ticker, period=period, auto_adjust=False, progress=False)
            
            if df.empty:
                print(f"  Warning: No data found for {ticker}")
                continue

            # 4. Flatten MultiIndex Columns (Fix for yfinance update)
            # If columns look like ('Close', 'AAPL'), we just want 'Close'
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            
            # 5. Select & Validate Columns
            # We strictly want these for RL environments
            desired_columns = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
            
            # Check which of our desired columns actually exist in the download
            available_columns = [col for col in desired_columns if col in df.columns]
            
            # Filter the dataframe to only those columns
            df = df[available_columns]
            
            # Drop any rows with missing data (NaNs) to prevent training crashes
            df.dropna(inplace=True)
            
            # 6. Save to CSV
            file_path = os.path.join(destination_folder, f"{ticker}.csv")
            df.to_csv(file_path)
            print(f"  Success: Saved {len(df)} rows to {file_path}")
            
        except Exception as e:
            print(f"  Error downloading {ticker}: {e}")

if __name__ == "__main__":
    # Define the tickers
    target_tickers = [
        # S&P 500 (US) - High Liquidity & Volatility
        "NVDA", "TSLA", "AAPL", "JPM", "SPY",
        # Indonesia (IDX) - Local Context
        "PGAS", # Proxy for Pertamina (Subsidiary)
        "AALI", # Kelapa Sawit (Palm Oil)
        "BBRI"  # High Liquidity Bank
    ]
    
    # Run the downloader
    download_ticker_data(target_tickers)