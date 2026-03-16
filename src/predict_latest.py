"""
Prediction Module for Stock Price Prediction
Use trained model to predict next-day stock closing price
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import DEFAULT_STOCK_SYMBOL, MODEL_FILE
from src.train_model import load_model


def fetch_latest_data(symbol=None):
    """
    Fetch latest stock data from Yahoo Finance
    
    Args:
        symbol: Stock symbol (e.g., 'AAPL')
        
    Returns:
        DataFrame with latest stock data
    """
    try:
        import yfinance as yf
    except ImportError:
        print("yfinance not installed. Install with: pip install yfinance")
        return None
    
    if symbol is None:
        symbol = DEFAULT_STOCK_SYMBOL
    
    print(f"\n--- Fetching Latest Data for {symbol} ---")
    
    # Get recent data (last 60 days for feature calculation)
    ticker = yf.Ticker(symbol)
    df = ticker.history(period='60d')
    
    if df.empty:
        raise ValueError(f"No data fetched for symbol: {symbol}")
    
    # Reset index to get date as column
    df = df.reset_index()
    df.rename(columns={'Date': 'date'}, inplace=True)
    
    # Convert column names to lowercase for consistency
    df.columns = [col.lower() for col in df.columns]
    
    print(f"Fetched {len(df)} days of data")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    
    return df


def prepare_features_for_prediction(df):
    """
    Prepare features from the latest data for prediction
    
    Args:
        df: DataFrame with stock data (OHLCV)
        
    Returns:
        DataFrame with engineered features
    """
    from src.feature_engineering import (
        create_lag_features, create_moving_average_features,
        create_price_change_features, create_volume_features,
        create_technical_indicators
    )
    
    print("\n--- Preparing Features ---")
    
    # Apply feature engineering
    df = create_lag_features(df, target_column='close')
    df = create_moving_average_features(df, target_column='close')
    df = create_price_change_features(df, target_column='close')
    df = create_volume_features(df)
    df = create_technical_indicators(df)
    
    # Drop rows with NaN
    df = df.dropna()
    
    print(f"Features prepared. Shape: {df.shape}")
    
    return df


def get_prediction_features(df, feature_columns):
    """
    Extract features for prediction
    
    Args:
        df: DataFrame with all features
        feature_columns: List of feature column names
        
    Returns:
        Feature matrix for prediction
    """
    # Get the latest row (most recent data)
    latest = df[feature_columns].iloc[-1:]
    
    return latest


def predict_next_day(model, df, feature_columns):
    """
    Predict next-day stock closing price
    
    Args:
        model: Trained model
        df: DataFrame with prepared features
        feature_columns: List of feature column names
        
    Returns:
        Predicted price and date
    """
    print("\n--- Making Prediction ---")
    
    # Get features for prediction
    X_pred = get_prediction_features(df, feature_columns)
    
    # Make prediction
    predicted_price = model.predict(X_pred)[0]
    
    # Get the last date in the data
    last_date = df['date'].iloc[-1]
    
    # Calculate next day
    next_day = last_date + pd.Timedelta(days=1)
    
    print(f"Last available date: {last_date}")
    print(f"Last closing price: ${df['close'].iloc[-1]:.2f}")
    print(f"Predicted next-day price: ${predicted_price:.2f}")
    
    return predicted_price, next_day


def predict_latest(symbol=None, model_path=None):
    """
    Full prediction pipeline for latest stock data
    
    Args:
        symbol: Stock symbol to predict
        model_path: Path to trained model
        
    Returns:
        Dictionary with prediction results
    """
    print("\n" + "="*50)
    print("NEXT-DAY PRICE PREDICTION")
    print("="*50)
    
    # Load model
    model_data = load_model(model_path)
    
    # Handle both old format (just model) and new format (dict)
    if isinstance(model_data, tuple):
        model, saved_feature_columns = model_data
    else:
        model = model_data
        saved_feature_columns = None
    
    # Fetch latest data
    df = fetch_latest_data(symbol)
    
    # Prepare features
    df = prepare_features_for_prediction(df)
    
    # Get feature columns - must match training features
    if saved_feature_columns:
        feature_columns = saved_feature_columns
    else:
        exclude_cols = ['date', 'close', 'stock_name', 'Name', 'dividends', 'stock splits']
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        feature_columns = [col for col in numeric_cols if col not in exclude_cols]
    
    # Make prediction
    predicted_price, next_day = predict_next_day(model, df, feature_columns)
    
    result = {
        'symbol': symbol or DEFAULT_STOCK_SYMBOL,
        'last_date': str(df['date'].iloc[-1].date()),
        'last_close': float(df['close'].iloc[-1]),
        'predicted_date': str(next_day.date()),
        'predicted_price': float(predicted_price),
        'change': float(predicted_price - df['close'].iloc[-1]),
        'change_pct': float((predicted_price - df['close'].iloc[-1]) / df['close'].iloc[-1] * 100)
    }
    
    print("\n--- Prediction Result ---")
    print(f"Symbol: {result['symbol']}")
    print(f"Last Date: {result['last_date']}")
    print(f"Last Close: ${result['last_close']:.2f}")
    print(f"Predicted Date: {result['predicted_date']}")
    print(f"Predicted Price: ${result['predicted_price']:.2f}")
    print(f"Change: ${result['change']:.2f} ({result['change_pct']:.2f}%)")
    
    return result


if __name__ == "__main__":
    try:
        result = predict_latest()
    except Exception as e:
        print(f"Error: {e}")
        print("\nPlease ensure you have a trained model first.")
