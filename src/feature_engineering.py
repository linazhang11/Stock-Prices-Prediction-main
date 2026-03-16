"""
Feature Engineering Module for Stock Price Prediction
Generates time-series features: lag features and moving averages
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import LAG_FEATURES, MA_WINDOWS


def create_lag_features(df, target_column='close', lags=None):
    """
    Create lag features for the target column
    
    Args:
        df: DataFrame to process
        target_column: Column to create lags for
        lags: List of lag days. If None, uses config LAG_FEATURES
        
    Returns:
        DataFrame with lag features added
    """
    if lags is None:
        lags = LAG_FEATURES
    
    print(f"\n--- Creating Lag Features ---")
    print(f"Target: {target_column}, Lags: {lags}")
    
    for lag in lags:
        df[f'lag_{lag}'] = df[target_column].shift(lag)
        print(f"Created: lag_{lag}")
    
    return df


def create_moving_average_features(df, target_column='close', windows=None):
    """
    Create moving average features
    
    Args:
        df: DataFrame to process
        target_column: Column to calculate MA for
        windows: List of window sizes. If None, uses config MA_WINDOWS
        
    Returns:
        DataFrame with moving average features added
    """
    if windows is None:
        windows = MA_WINDOWS
    
    print(f"\n--- Creating Moving Average Features ---")
    print(f"Target: {target_column}, Windows: {windows}")
    
    for window in windows:
        df[f'ma_{window}'] = df[target_column].rolling(window=window).mean()
        print(f"Created: ma_{window}")
    
    return df


def create_price_change_features(df, target_column='close'):
    """
    Create price change features
    
    Args:
        df: DataFrame to process
        target_column: Column to calculate changes for
        
    Returns:
        DataFrame with price change features added
    """
    print(f"\n--- Creating Price Change Features ---")
    
    # Daily price change
    df['price_change'] = df[target_column].diff()
    df['price_change_pct'] = df[target_column].pct_change()
    
    # Return features
    df['return_1'] = df[target_column].pct_change(1)
    df['return_5'] = df[target_column].pct_change(5)
    df['return_10'] = df[target_column].pct_change(10)
    
    # Momentum features
    df['momentum_5'] = df[target_column] - df[target_column].shift(5)
    df['momentum_10'] = df[target_column] - df[target_column].shift(10)
    df['momentum_20'] = df[target_column] - df[target_column].shift(20)
    
    # Volatility (rolling standard deviation)
    df['volatility_7'] = df[target_column].rolling(window=7).std()
    df['volatility_30'] = df[target_column].rolling(window=30).std()
    
    # Price range
    df['daily_range'] = df['high'] - df['low']
    df['daily_range_pct'] = (df['high'] - df['low']) / df[target_column]
    
    print("Created: price_change, price_change_pct, return, momentum, volatility, daily_range")
    
    return df


def create_volume_features(df):
    """
    Create volume-based features
    
    Args:
        df: DataFrame to process
        
    Returns:
        DataFrame with volume features added
    """
    print(f"\n--- Creating Volume Features ---")
    
    # Volume moving averages
    df['volume_ma_7'] = df['volume'].rolling(window=7).mean()
    df['volume_ma_30'] = df['volume'].rolling(window=30).mean()
    
    # Volume change
    df['volume_change'] = df['volume'].diff()
    df['volume_change_pct'] = df['volume'].pct_change()
    
    print("Created: volume_ma_7, volume_ma_30, volume_change, volume_change_pct")
    
    return df


def create_technical_indicators(df):
    """
    Create additional technical indicators
    
    Args:
        df: DataFrame to process
        
    Returns:
        DataFrame with technical indicators added
    """
    print(f"\n--- Creating Technical Indicators ---")
    
    # RSI (Relative Strength Index)
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # MACD
    exp1 = df['close'].ewm(span=12, adjust=False).mean()
    exp2 = df['close'].ewm(span=26, adjust=False).mean()
    df['macd'] = exp1 - exp2
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    
    # Bollinger Bands
    df['bb_middle'] = df['close'].rolling(window=20).mean()
    df['bb_std'] = df['close'].rolling(window=20).std()
    df['bb_upper'] = df['bb_middle'] + (df['bb_std'] * 2)
    df['bb_lower'] = df['bb_middle'] - (df['bb_std'] * 2)
    
    print("Created: rsi, macd, macd_signal, bollinger_bands")
    
    return df


def engineer_features(df, target_column='close', save_path=None):
    """
    Full feature engineering pipeline
    
    Args:
        df: DataFrame to process
        target_column: Target column for prediction
        save_path: Path to save processed data (optional)
        
    Returns:
        DataFrame with all features added
    """
    print("\n" + "="*50)
    print("FEATURE ENGINEERING PIPELINE")
    print("="*50)
    
    # Create all features
    df = create_lag_features(df, target_column)
    df = create_moving_average_features(df, target_column)
    df = create_price_change_features(df, target_column)
    df = create_volume_features(df)
    df = create_technical_indicators(df)
    
    # Drop rows with NaN values (due to lag/rolling operations)
    original_len = len(df)
    df = df.dropna()
    print(f"\nDropped {original_len - len(df)} rows with NaN values")
    
    # Replace infinity values with NaN and then drop those rows
    df = df.replace([np.inf, -np.inf], np.nan)
    original_len = len(df)
    df = df.dropna()
    print(f"Dropped {original_len - len(df)} rows with infinity values")
    print(f"Final shape: {df.shape}")
    
    # Save if path provided
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"Feature-engineered data saved to: {save_path}")
    
    return df


def get_feature_columns(df, exclude_columns=None):
    """
    Get list of feature columns for model training
    
    Args:
        df: DataFrame with features
        exclude_columns: Columns to exclude (e.g., target, date)
        
    Returns:
        List of feature column names
    """
    if exclude_columns is None:
        exclude_columns = ['date', 'close', 'stock_name']
    
    feature_cols = [col for col in df.columns if col not in exclude_columns]
    return feature_cols


if __name__ == "__main__":
    # Test feature engineering
    from src.data_loader import load_stock_data
    from src.preprocessing import preprocess_stock_data
    
    try:
        df = load_stock_data()
        df = preprocess_stock_data(df)
        df = engineer_features(df)
        print("\nFeature columns:", df.columns.tolist())
    except FileNotFoundError as e:
        print(f"Error: {e}")
