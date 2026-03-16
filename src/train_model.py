"""
Model Training Module for Stock Price Prediction
Train Random Forest, XGBoost, or Linear Regression models
"""

import pandas as pd
import numpy as np
import joblib
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import (
    TEST_SIZE, RANDOM_STATE, MODEL_FILE,
    RANDOM_FOREST_PARAMS, XGBOOST_PARAMS, LINEAR_REGRESSION_PARAMS
)
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor


def split_data(df, feature_columns, target_column='close', test_size=0.2):
    """
    Split data into training and testing sets (time-based split)
    
    Args:
        df: DataFrame with features
        feature_columns: List of feature column names
        target_column: Target column name
        test_size: Proportion of test data
        
    Returns:
        X_train, X_test, y_train, y_test
    """
    print("\n--- Splitting Data ---")
    print(f"Test size: {test_size * 100}%")
    
    X = df[feature_columns]
    y = df[target_column]
    
    # Time-based split (last 20% as test)
    split_idx = int(len(df) * (1 - test_size))
    
    X_train = X.iloc[:split_idx]
    X_test = X.iloc[split_idx:]
    y_train = y.iloc[:split_idx]
    y_test = y.iloc[split_idx:]
    
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    
    return X_train, X_test, y_train, y_test


def train_random_forest(X_train, y_train, params=None):
    """
    Train Random Forest Regressor
    
    Args:
        X_train: Training features
        y_train: Training target
        params: Model parameters
        
    Returns:
        Trained model
    """
    if params is None:
        params = RANDOM_FOREST_PARAMS.copy()
    
    # Add verbose and n_jobs for progress display and faster training
    params['verbose'] = 1
    params['n_jobs'] = -1  # Use all CPU cores
    
    print("\n--- Training Random Forest ---")
    print(f"Parameters: {params}")
    print("Training progress:")
    
    model = RandomForestRegressor(**params)
    model.fit(X_train, y_train)
    
    print("\nRandom Forest training complete")
    return model


def train_xgboost(X_train, y_train, params=None):
    """
    Train XGBoost Regressor
    
    Args:
        X_train: Training features
        y_train: Training target
        params: Model parameters
        
    Returns:
        Trained model
    """
    if params is None:
        params = XGBOOST_PARAMS
    
    print("\n--- Training XGBoost ---")
    print(f"Parameters: {params}")
    
    model = XGBRegressor(**params)
    model.fit(X_train, y_train)
    
    print("XGBoost training complete")
    return model


def train_linear_regression(X_train, y_train, params=None):
    """
    Train Linear Regression model
    
    Args:
        X_train: Training features
        y_train: Training target
        params: Model parameters
        
    Returns:
        Trained model
    """
    if params is None:
        params = LINEAR_REGRESSION_PARAMS
    
    print("\n--- Training Linear Regression ---")
    print(f"Parameters: {params}")
    
    model = LinearRegression(**params)
    model.fit(X_train, y_train)
    
    print("Linear Regression training complete")
    return model


def train_model(df, model_type='random_forest', save_model=True):
    """
    Full model training pipeline
    
    Args:
        df: DataFrame with features
        model_type: Type of model to train
                   Options: 'random_forest', 'xgboost', 'linear_regression'
        save_model: Whether to save the trained model
        
    Returns:
        Trained model and feature columns
    """
    print("\n" + "="*50)
    print(f"TRAINING MODEL: {model_type.upper()}")
    print("="*50)
    
    # Get feature columns (exclude non-feature columns and non-numeric columns)
    exclude_cols = ['date', 'close', 'stock_name', 'Name']
    
    # Select only numeric columns for features
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    feature_columns = [col for col in numeric_cols if col not in exclude_cols]
    
    # Sort feature columns to ensure consistent order
    feature_columns = sorted(feature_columns)
    
    print(f"Feature columns ({len(feature_columns)}): {feature_columns[:5]}...")
    
    # Split data
    X_train, X_test, y_train, y_test = split_data(
        df, feature_columns, test_size=TEST_SIZE
    )
    
    # Train model based on type
    if model_type == 'random_forest':
        model = train_random_forest(X_train, y_train)
    elif model_type == 'xgboost':
        model = train_xgboost(X_train, y_train)
    elif model_type == 'linear_regression':
        model = train_linear_regression(X_train, y_train)
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    # Save model with feature columns
    if save_model:
        os.makedirs(os.path.dirname(MODEL_FILE), exist_ok=True)
        model_data = {
            'model': model,
            'feature_columns': feature_columns
        }
        joblib.dump(model_data, MODEL_FILE)
        print(f"\nModel saved to: {MODEL_FILE}")
    
    # Return model, test data, and feature columns for evaluation
    return model, X_test, y_test, feature_columns


def load_model(model_path=None):
    """
    Load a trained model from disk
    
    Args:
        model_path: Path to model file
        
    Returns:
        Loaded model (dict with 'model' and 'feature_columns') or just model
    """
    if model_path is None:
        model_path = MODEL_FILE
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    model_data = joblib.load(model_path)
    
    # Handle both old format (just model) and new format (dict)
    if isinstance(model_data, dict):
        print(f"Model loaded from: {model_path}")
        return model_data['model'], model_data.get('feature_columns')
    else:
        print(f"Model loaded from: {model_path}")
        return model_data, None


if __name__ == "__main__":
    # Test model training
    from src.data_loader import load_stock_data
    from src.preprocessing import preprocess_stock_data
    from src.feature_engineering import engineer_features
    
    try:
        df = load_stock_data()
        df = preprocess_stock_data(df)
        df = engineer_features(df)
        model, X_test, y_test, feature_cols = train_model(df, model_type='random_forest')
    except FileNotFoundError as e:
        print(f"Error: {e}")
