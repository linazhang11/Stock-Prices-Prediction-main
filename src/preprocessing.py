"""
Data Preprocessing Module for Stock Price Prediction
Handles missing values, duplicates, and date sorting
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def handle_missing_values(df):
    """
    Handle missing values in the dataset
    
    Args:
        df: DataFrame to process
        
    Returns:
        DataFrame with missing values handled
    """
    print("\n--- Handling Missing Values ---")
    print(f"Missing values before:\n{df.isnull().sum()}")
    
    # Forward fill for time series data
    df = df.ffill()
    df = df.bfill()
    
    # If still missing, drop those rows
    df = df.dropna()
    
    print(f"Missing values after: {df.isnull().sum().sum()}")
    return df


def remove_duplicates(df):
    """
    Remove duplicate records from the dataset
    
    Args:
        df: DataFrame to process
        
    Returns:
        DataFrame without duplicates
    """
    print("\n--- Removing Duplicates ---")
    print(f"Shape before: {df.shape}")
    
    # Check for duplicates based on all columns
    duplicates = df.duplicated().sum()
    print(f"Duplicates found: {duplicates}")
    
    df = df.drop_duplicates()
    
    print(f"Shape after: {df.shape}")
    return df


def sort_by_date(df, date_column='date'):
    """
    Sort data by date column
    
    Args:
        df: DataFrame to process
        date_column: Name of the date column
        
    Returns:
        DataFrame sorted by date
    """
    print("\n--- Sorting by Date ---")
    
    if date_column not in df.columns:
        raise ValueError(f"Column '{date_column}' not found in DataFrame")
    
    # Convert to datetime if not already
    df[date_column] = pd.to_datetime(df[date_column])
    
    # Sort by date
    df = df.sort_values(by=date_column, ascending=True)
    df = df.reset_index(drop=True)
    
    print(f"Date range: {df[date_column].min()} to {df[date_column].max()}")
    return df


def validate_columns(df, required_columns):
    """
    Validate that required columns exist
    
    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return True


def preprocess_stock_data(df, date_column='date', save_path=None):
    """
    Full preprocessing pipeline for stock data
    
    Args:
        df: DataFrame to preprocess
        date_column: Name of the date column
        save_path: Path to save processed data (optional)
        
    Returns:
        Preprocessed DataFrame
    """
    print("\n" + "="*50)
    print("PREPROCESSING PIPELINE")
    print("="*50)
    
    # Required columns for stock data
    required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
    validate_columns(df, required_columns)
    
    # Step 1: Remove duplicates
    df = remove_duplicates(df)
    
    # Step 2: Sort by date
    df = sort_by_date(df, date_column)
    
    # Step 3: Handle missing values
    df = handle_missing_values(df)
    
    # Save if path provided
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"\nProcessed data saved to: {save_path}")
    
    print("\n--- Preprocessing Complete ---")
    print(f"Final shape: {df.shape}")
    
    return df


if __name__ == "__main__":
    # Test preprocessing
    from src.data_loader import load_stock_data
    
    try:
        df = load_stock_data()
        processed_df = preprocess_stock_data(df)
    except FileNotFoundError as e:
        print(f"Error: {e}")
