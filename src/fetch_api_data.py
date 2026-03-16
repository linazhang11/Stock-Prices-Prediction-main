"""
Fetch API Data Module for Stock Price Prediction
Fetch real-time stock data from Yahoo Finance API (ONLY for prediction)

Note: This module is used ONLY for fetching the latest data to make predictions.
Historical data for model training is downloaded from Kaggle using kaggle_data_loader.py
"""

import pandas as pd
import yfinance as yf
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import DEFAULT_STOCK_SYMBOL, PERIOD, RAW_DATA_DIR


def fetch_stock_data(symbol, period='5y', start=None, end=None):
    """
    Fetch stock data from Yahoo Finance
    
    Args:
        symbol: Stock symbol (e.g., 'AAPL', 'GOOGL', 'MSFT')
        period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        start: Start date (YYYY-MM-DD)
        end: End date (YYYY-MM-DD)
        
    Returns:
        DataFrame with stock data
    """
    print(f"\n--- Fetching Data for {symbol} ---")
    
    if start and end:
        df = yf.download(symbol, start=start, end=end)
    else:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
    
    if df.empty:
        raise ValueError(f"No data found for symbol: {symbol}")
    
    # Reset index to make date a column
    df = df.reset_index()
    
    # Add stock name column
    df['stock_name'] = symbol
    
    # Rename columns to lowercase
    df.columns = [col.lower() for col in df.columns]
    
    print(f"Fetched {len(df)} records")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    
    return df


def fetch_multiple_stocks(symbols, period='5y'):
    """
    Fetch data for multiple stocks
    
    Args:
        symbols: List of stock symbols
        period: Data period
        
    Returns:
        Combined DataFrame
    """
    print(f"\n--- Fetching Data for {len(symbols)} Stocks ---")
    
    dfs = []
    for symbol in symbols:
        try:
            df = fetch_stock_data(symbol, period=period)
            dfs.append(df)
            print(f"  {symbol}: {len(df)} records")
        except Exception as e:
            print(f"  {symbol}: Failed - {e}")
    
    if not dfs:
        raise ValueError("No data fetched for any symbol")
    
    # Combine all dataframes
    combined_df = pd.concat(dfs, ignore_index=True)
    print(f"\nTotal records: {len(combined_df)}")
    print(f"Stocks: {combined_df['stock_name'].unique().tolist()}")
    
    return combined_df


def save_to_csv(df, filename, save_dir=None):
    """
    Save DataFrame to CSV
    
    Args:
        df: DataFrame to save
        filename: Output filename
        save_dir: Directory to save to
        
    Returns:
        Path to saved file
    """
    if save_dir is None:
        save_dir = RAW_DATA_DIR
    
    os.makedirs(save_dir, exist_ok=True)
    
    filepath = os.path.join(save_dir, filename)
    df.to_csv(filepath, index=False)
    
    print(f"Data saved to: {filepath}")
    
    return filepath


def fetch_and_save(symbols=None, period='5y', filename='stocks.csv'):
    """
    Fetch stock data and save to CSV
    
    Args:
        symbols: List of stock symbols (default: ['AAPL'])
        period: Data period
        filename: Output filename
        
    Returns:
        Path to saved file
    """
    if symbols is None:
        symbols = [DEFAULT_STOCK_SYMBOL]
    
    # Fetch data
    if len(symbols) == 1:
        df = fetch_stock_data(symbols[0], period=period)
    else:
        df = fetch_multiple_stocks(symbols, period=period)
    
    # Save to CSV
    filepath = save_to_csv(df, filename)
    
    return filepath


def get_stock_info(symbol):
    """
    Get stock information
    
    Args:
        symbol: Stock symbol
        
    Returns:
        Dictionary with stock info
    """
    ticker = yf.Ticker(symbol)
    info = ticker.info
    
    print(f"\n--- Stock Info for {symbol} ---")
    print(f"Name: {info.get('shortName', 'N/A')}")
    print(f"Price: ${info.get('currentPrice', 'N/A')}")
    print(f"Market Cap: {info.get('marketCap', 'N/A')}")
    print(f"P/E Ratio: {info.get('trailingPE', 'N/A')}")
    
    return info


if __name__ == "__main__":
    # Example usage
    print("Fetching sample stock data...")
    
    # Fetch data for AAPL
    df = fetch_stock_data('AAPL', period='1y')
    print(f"\nData shape: {df.shape}")
    print(df.head())
