"""
Configuration settings for Stock Price Prediction System
"""

import os

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')
RESULTS_DIR = os.path.join(PROJECT_ROOT, 'results')
FIGURES_DIR = os.path.join(RESULTS_DIR, 'figures')

# Data files
RAW_STOCK_DATA = os.path.join(RAW_DATA_DIR, 'stocks.csv')
PROCESSED_STOCK_DATA = os.path.join(PROCESSED_DATA_DIR, 'stocks_processed.csv')
MODEL_FILE = os.path.join(MODELS_DIR, 'trained_model.pkl')
METRICS_FILE = os.path.join(RESULTS_DIR, 'metrics.json')

# Model parameters
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Feature engineering parameters
LAG_FEATURES = [1, 2, 3, 5, 7]  # Lag days
MA_WINDOWS = [7, 30]  # Moving average windows

# Model hyperparameters
RANDOM_FOREST_PARAMS = {
    'n_estimators': 100,
    'max_depth': 10,
    'min_samples_split': 5,
    'min_samples_leaf': 2,
    'random_state': RANDOM_STATE
}

XGBOOST_PARAMS = {
    'n_estimators': 100,
    'max_depth': 6,
    'learning_rate': 0.1,
    'random_state': RANDOM_STATE
}

LINEAR_REGRESSION_PARAMS = {
    'fit_intercept': True
}

# Kaggle dataset configuration
KAGGLE_DATASET = "sherrytp/stock-prices-5y"

# Yahoo Finance parameters (only for real-time prediction)
DEFAULT_STOCK_SYMBOL = 'AAPL'
PERIOD = '5y'  # 5 years of historical data
