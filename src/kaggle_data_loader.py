"""
Kaggle Data Loader Module for Stock Price Prediction
Download historical stock data from Kaggle using kagglehub
"""

import pandas as pd
import os
import sys
import shutil

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import RAW_DATA_DIR, RAW_STOCK_DATA

KAGGLE_DATASET_PATH = "sherrytp/stock-prices-5y"


def download_kaggle_data(save_dir=None):
    """
    Download stock price dataset from Kaggle
    
    Args:
        save_dir: Directory to save the dataset
        
    Returns:
        Path to the downloaded dataset
    """
    try:
        import kagglehub
    except ImportError:
        print("kagglehub not installed. Install with: pip install kagglehub")
        raise ImportError("Please install kagglehub: pip install kagglehub")
    
    print("\n--- Downloading Dataset from Kaggle ---")
    print(f"Dataset: {KAGGLE_DATASET_PATH}")
    
    # Download latest version
    path = kagglehub.dataset_download(KAGGLE_DATASET_PATH)
    
    print(f"Downloaded to: {path}")
    
    return path


def find_csv_file(download_path):
    """
    Find the CSV file in the downloaded dataset
    
    Args:
        download_path: Path to the downloaded dataset
        
    Returns:
        Path to the CSV file
    """
    # List all files in the directory
    for root, dirs, files in os.walk(download_path):
        for file in files:
            if file.endswith('.csv'):
                csv_path = os.path.join(root, file)
                print(f"Found CSV file: {csv_path}")
                return csv_path
    
    raise FileNotFoundError("No CSV file found in downloaded dataset")


def load_kaggle_data(save_to_raw=True):
    """
    Download and load data from Kaggle
    
    Args:
        save_to_raw: Whether to copy data to raw directory
        
    Returns:
        DataFrame with stock data
    """
    # Download dataset
    download_path = download_kaggle_data()
    
    # Find CSV file
    csv_path = find_csv_file(download_path)
    
    # Load data
    print("\n--- Loading Data ---")
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} records")
    print(f"Columns: {df.columns.tolist()}")
    
    # Save to raw directory if needed
    if save_to_raw:
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        dest_path = os.path.join(RAW_DATA_DIR, 'stocks.csv')
        df.to_csv(dest_path, index=False)
        print(f"Data saved to: {dest_path}")
        return df, dest_path
    
    return df, csv_path


def download_and_save():
    """
    Download Kaggle data and save to raw directory
    
    Returns:
        Path to saved file
    """
    df, path = load_kaggle_data(save_to_raw=True)
    return path


if __name__ == "__main__":
    # Test downloading
    try:
        path = download_and_save()
        print(f"\nDataset downloaded and saved to: {path}")
    except Exception as e:
        print(f"Error: {e}")
