"""
Data Loading Module for Stock Price Prediction
Handles loading historical stock data from CSV files
"""

import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import RAW_STOCK_DATA


def load_stock_data(file_path=None):
    """
    Load historical stock data from CSV file
    
    Args:
        file_path: Path to CSV file. If None, uses default from config
        
    Returns:
        DataFrame with stock data
    """
    if file_path is None:
        file_path = RAW_STOCK_DATA
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")
    
    df = pd.read_csv(file_path)
    print(f"Loaded {len(df)} records from {file_path}")
    print(f"Columns: {df.columns.tolist()}")
    
    return df


def load_multiple_stocks(file_paths):
    """
    Load and combine multiple stock data files
    
    Args:
        file_paths: List of paths to CSV files
        
    Returns:
        Combined DataFrame
    """
    dfs = []
    for path in file_paths:
        df = pd.read_csv(path)
        dfs.append(df)
    
    combined_df = pd.concat(dfs, ignore_index=True)
    print(f"Combined {len(dfs)} files with total {len(combined_df)} records")
    
    return combined_df


def get_data_info(df):
    """
    Display information about the loaded data
    
    Args:
        df: DataFrame to analyze
    """
    print("\n" + "="*50)
    print("DATA INFO")
    print("="*50)
    print(f"Shape: {df.shape}")
    print(f"\nColumn Types:\n{df.dtypes}")
    print(f"\nMissing Values:\n{df.isnull().sum()}")
    print(f"\nBasic Statistics:\n{df.describe()}")


if __name__ == "__main__":
    try:
        df = load_stock_data()
        get_data_info(df)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nPlease ensure you have the stock data CSV file in the data/raw directory")
