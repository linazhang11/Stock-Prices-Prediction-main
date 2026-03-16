"""
Main Program for Stock Price Prediction System
End-to-end pipeline: data loading, preprocessing, feature engineering,
model training, evaluation, and prediction
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.config import (
    RAW_STOCK_DATA, PROCESSED_STOCK_DATA, MODEL_FILE,
    DEFAULT_STOCK_SYMBOL
)
from src.data_loader import load_stock_data, get_data_info
from src.preprocessing import preprocess_stock_data
from src.feature_engineering import engineer_features, get_feature_columns
from src.train_model import train_model, load_model
from src.evaluate_model import full_evaluation
from src.kaggle_data_loader import download_and_save
from src.predict_latest import predict_latest
from src.backtest import run_backtest


def main():
    """
    Main function to run the complete stock price prediction pipeline
    """
    print("="*60)
    print("STOCK PRICE PREDICTION SYSTEM")
    print("="*60)
    
    # Step 1: Check for data, download from Kaggle if not exists
    if not os.path.exists(RAW_STOCK_DATA):
        print("\nNo historical data found. Downloading from Kaggle...")
        download_and_save()
    
    # Step 2: Load data
    print("\n" + "="*60)
    print("STEP 1: DATA LOADING")
    print("="*60)
    df = load_stock_data()
    get_data_info(df)
    
    # Step 3: Preprocess data
    print("\n" + "="*60)
    print("STEP 2: DATA PREPROCESSING")
    print("="*60)
    df = preprocess_stock_data(df, save_path=PROCESSED_STOCK_DATA)
    
    # Step 4: Feature engineering
    print("\n" + "="*60)
    print("STEP 3: FEATURE ENGINEERING")
    print("="*60)
    df = engineer_features(df, save_path=PROCESSED_STOCK_DATA)
    
    # Get feature columns
    feature_columns = get_feature_columns(df)
    print(f"\nTotal features: {len(feature_columns)}")
    
    # Step 5: Train model
    print("\n" + "="*60)
    print("STEP 4: MODEL TRAINING")
    print("="*60)
    model, X_test, y_test, feature_cols = train_model(
        df, 
        model_type='random_forest',
        save_model=True
    )
    
    # Step 6: Evaluate model
    print("\n" + "="*60)
    print("STEP 5: MODEL EVALUATION")
    print("="*60)
    metrics = full_evaluation(model, X_test, y_test, feature_columns)
    
    # Step 7: Make prediction for next day
    print("\n" + "="*60)
    print("STEP 6: NEXT-DAY PREDICTION")
    print("="*60)
    try:
        result = predict_latest(symbol=DEFAULT_STOCK_SYMBOL)
    except Exception as e:
        print(f"Prediction failed: {e}")
        print("This is normal if no trained model exists yet.")
    
    print("\n" + "="*60)
    print("PIPELINE COMPLETE")
    print("="*60)
    print(f"\nResults:")
    print(f"  - Model saved to: {MODEL_FILE}")
    print(f"  - Metrics saved to: {os.path.join(os.path.dirname(MODEL_FILE), '..', 'results', 'metrics.json')}")
    print(f"  - Predictions saved to: {os.path.join(os.path.dirname(MODEL_FILE), '..', 'results', 'figures')}")


def train_only():
    """
    Train and evaluate model only (skip prediction)
    """
    print("Training model...")
    
    # Check for data, download from Kaggle if not exists
    if not os.path.exists(RAW_STOCK_DATA):
        print("\nNo historical data found. Downloading from Kaggle...")
        download_and_save()
    
    # Load and process data
    df = load_stock_data()
    df = preprocess_stock_data(df)
    df = engineer_features(df)
    
    # Train model
    model, X_test, y_test, feature_cols = train_model(
        df, 
        model_type='random_forest',
        save_model=True
    )
    
    # Evaluate
    metrics = full_evaluation(model, X_test, y_test, feature_cols)
    
    return model, metrics


def predict_only(symbol=None):
    """
    Make prediction only (requires trained model)
    """
    if symbol is None:
        symbol = DEFAULT_STOCK_SYMBOL
    
    result = predict_latest(symbol=symbol)
    return result


def backtest_only(symbol=None, start_date='2023-01-01', end_date='2024-01-01', retrain=False):
    """
    Run backtesting on historical data
    """
    if symbol is None:
        symbol = DEFAULT_STOCK_SYMBOL
    
    results, metrics, strategy_metrics = run_backtest(
        model_path=MODEL_FILE,
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        retrain=retrain
    )
    return results, metrics, strategy_metrics


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Stock Price Prediction System')
    parser.add_argument('--mode', type=str, choices=['full', 'train', 'predict', 'backtest'],
                       default='full', help='Run mode')
    parser.add_argument('--symbol', type=str, default=DEFAULT_STOCK_SYMBOL,
                       help='Stock symbol')
    parser.add_argument('--start', type=str, default='2023-01-01',
                       help='Start date for backtest (YYYY-MM-DD)')
    parser.add_argument('--end', type=str, default='2024-01-01',
                       help='End date for backtest (YYYY-MM-DD)')
    parser.add_argument('--retrain', action='store_true',
                       help='Enable Walk-Forward Retraining for backtest')
    
    args = parser.parse_args()
    
    if args.mode == 'full':
        main()
    elif args.mode == 'train':
        train_only()
    elif args.mode == 'predict':
        predict_only(args.symbol)
    elif args.mode == 'backtest':
        backtest_only(args.symbol, args.start, args.end, args.retrain)
