"""
Backtesting Module for Stock Price Prediction
Evaluate model performance on historical periods using rolling predictions
Supports Walk-Forward Retraining and Trading Strategy Simulation
"""

import pandas as pd
import numpy as np
import yfinance as yf
import os
import sys
import json
import joblib

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import MODEL_FILE, RESULTS_DIR, RANDOM_FOREST_PARAMS
from src.feature_engineering import (
    create_lag_features, create_moving_average_features,
    create_price_change_features, create_volume_features,
    create_technical_indicators
)
from sklearn.ensemble import RandomForestRegressor


def prepare_features(df):
    """
    Apply feature engineering to a dataframe
    
    Args:
        df: DataFrame with stock data
        
    Returns:
        DataFrame with features
    """
    df = create_lag_features(df, target_column='close')
    df = create_moving_average_features(df, target_column='close')
    df = create_price_change_features(df, target_column='close')
    df = create_volume_features(df)
    df = create_technical_indicators(df)
    
    # Handle infinity values
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    
    return df


def get_feature_columns(df):
    """
    Get feature columns for prediction
    
    Args:
        df: DataFrame with features
        
    Returns:
        List of feature column names
    """
    exclude_cols = ['date', 'close', 'stock_name', 'Name', 'dividends', 'stock splits']
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    feature_columns = [col for col in numeric_cols if col not in exclude_cols]
    return sorted(feature_columns)


def train_model_for_backtest(X_train, y_train):
    """
    Train a model for backtesting
    
    Args:
        X_train: Training features
        y_train: Training target
        
    Returns:
        Trained model
    """
    params = RANDOM_FOREST_PARAMS.copy()
    params['verbose'] = 0
    params['n_jobs'] = -1
    
    model = RandomForestRegressor(**params)
    model.fit(X_train, y_train)
    
    return model


def run_backtest(model_path, symbol, start_date, end_date, retrain=False):
    """
    Run backtesting on historical data
    
    Args:
        model_path: Path to trained model (only used if retrain=False)
        symbol: Stock symbol
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        retrain: If True, retrain model for each prediction (Walk-Forward)
        
    Returns:
        Dictionary with backtest results and metrics
    """
    print("\n" + "="*50)
    print("BACKTESTING")
    print("="*50)
    print(f"Symbol: {symbol}")
    print(f"Period: {start_date} → {end_date}")
    print(f"Walk-Forward Retraining: {'Enabled' if retrain else 'Disabled'}")
    
    # Load model (only if not retraining)
    if not retrain:
        print("\nLoading model...")
        model_data = joblib.load(model_path)
        
        if isinstance(model_data, dict):
            model = model_data['model']
            saved_feature_columns = model_data.get('feature_columns')
        else:
            model = model_data
            saved_feature_columns = None
        
        print(f"Model loaded from: {model_path}")
    else:
        model = None
        saved_feature_columns = None
    
    # Download historical data
    print(f"Downloading historical data for {symbol}...")
    df = yf.download(symbol, start=start_date, end=end_date, progress=False)
    
    if df.empty:
        raise ValueError(f"No data found for {symbol} between {start_date} and {end_date}")
    
    # Handle MultiIndex columns from yfinance
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    # Reset index and convert columns
    df = df.reset_index()
    df.columns = [col.lower() for col in df.columns]
    
    # Need some historical data before start_date for feature generation
    print("Downloading extended historical data for feature generation...")
    extended_start = pd.to_datetime(start_date) - pd.Timedelta(days=120)
    df_extended = yf.download(symbol, start=extended_start, end=end_date, progress=False)
    
    # Handle MultiIndex columns from yfinance
    if isinstance(df_extended.columns, pd.MultiIndex):
        df_extended.columns = df_extended.columns.get_level_values(0)
    
    df_extended = df_extended.reset_index()
    df_extended.columns = [col.lower() for col in df_extended.columns]
    
    print(f"Total data points: {len(df_extended)}")
    
    # Apply feature engineering to extended data
    print("Preparing features...")
    df_extended = prepare_features(df_extended)
    
    # Get feature columns
    if saved_feature_columns:
        feature_columns = saved_feature_columns
    else:
        feature_columns = get_feature_columns(df_extended)
    
    print(f"Feature columns: {len(feature_columns)}")
    
    # Find the index where our backtest period starts
    start_idx = df_extended[df_extended['date'] >= pd.to_datetime(start_date)].index[0]
    
    # Rolling predictions
    print("\nRunning rolling predictions...")
    results = []
    
    # Filter to backtest period
    df_test = df_extended[df_extended['date'] >= pd.to_datetime(start_date)].copy()
    total_days = len(df_test)
    
    # Training data (data before backtest period)
    df_train = df_extended[df_extended['date'] < pd.to_datetime(start_date)].copy()
    
    # Strategy parameters
    THRESHOLD = 0.003  # 0.3% threshold
    
    for i, (idx, row) in enumerate(df_test.iterrows()):
        # Get training data up to current day
        current_train = df_extended.loc[:idx].copy()
        
        if len(current_train) < 30:
            continue
        
        # Get features and target
        X_train = current_train[feature_columns]
        y_train = current_train['close']
        
        # Train or use loaded model
        if retrain:
            if i % 20 == 0 or i == 0:
                print(f"Retraining model at step {i+1}...")
            model = train_model_for_backtest(X_train, y_train)
        
        # Get features for prediction
        X_pred = current_train[feature_columns].iloc[-1:]
        
        # Predict
        predicted_price = model.predict(X_pred)[0]
        
        # Get actual price (next day)
        if idx + 1 < len(df_extended):
            actual_price = df_extended.loc[idx + 1, 'close']
            prev_close = row['close']
            
            # Get ma_30 for trend filter
            ma_30 = row.get('ma_30', prev_close)
            if pd.isna(ma_30):
                ma_30 = prev_close
            
            # Calculate predicted return
            predicted_return = (predicted_price - prev_close) / prev_close
            
            # Calculate changes
            predicted_change = predicted_price - prev_close
            actual_change = actual_price - prev_close
            
            # Direction correctness
            direction_correct = (np.sign(predicted_change) == np.sign(actual_change))
            
            # Error
            error = predicted_price - actual_price
            
            # Trading strategy simulation with threshold and trend filter
            # Step 1: Check threshold
            # Step 2: Apply trend filter using ma_30
            
            position = 0  # Default: no trade
            
            if predicted_return > THRESHOLD and prev_close > ma_30:
                # Predicted uptrend and price above MA30 → Long
                position = 1
            elif predicted_return < -THRESHOLD and prev_close < ma_30:
                # Predicted downtrend and price below MA30 → Short
                position = -1
            else:
                # No trade (below threshold or against trend)
                position = 0
            
            # Actual return
            actual_return = (actual_price - prev_close) / prev_close
            
            # Strategy return: position * actual_return
            strategy_return = position * actual_return
            
            # Buy and hold return
            buy_hold_return = actual_return
            
            results.append({
                'date': df_extended.loc[idx + 1, 'date'],
                'predicted_price': predicted_price,
                'actual_price': actual_price,
                'previous_close': prev_close,
                'predicted_change': predicted_change,
                'actual_change': actual_change,
                'direction_correct': direction_correct,
                'error': error,
                'position': position,
                'actual_return': actual_return,
                'strategy_return': strategy_return,
                'buy_hold_return': buy_hold_return
            })
        
        # Progress
        if (i + 1) % 20 == 0 or (i + 1) == total_days:
            print(f"Processing day {i + 1} / {total_days}")
    
    # Create results DataFrame
    results_df = pd.DataFrame(results)
    
    if len(results_df) == 0:
        raise ValueError("No predictions generated")
    
    print(f"\nTotal predictions: {len(results_df)}")
    
    # Compute metrics
    metrics = compute_metrics(results_df)
    
    # Compute strategy metrics
    strategy_metrics = compute_strategy_metrics(results_df)
    
    # Print metrics
    print("\n" + "="*50)
    print("BACKTEST RESULTS")
    print("="*50)
    print(f"MAE: {metrics['MAE']:.2f}")
    print(f"RMSE: {metrics['RMSE']:.2f}")
    print(f"R2: {metrics['R2']:.4f}")
    print(f"Directional Accuracy: {metrics['Directional Accuracy']:.1f}%")
    print(f"Total Predictions: {metrics['Total Predictions']}")
    print("\n--- Strategy Performance ---")
    print(f"Strategy Return: {strategy_metrics['Total Strategy Return']:.2%}")
    print(f"Buy & Hold Return: {strategy_metrics['Buy and Hold Return']:.2%}")
    print(f"Max Drawdown: {strategy_metrics['Max Drawdown']:.2%}")
    if strategy_metrics.get('Sharpe Ratio'):
        print(f"Sharpe Ratio: {strategy_metrics['Sharpe Ratio']:.2f}")
    print(f"Trade Frequency: {strategy_metrics['Trade Frequency']:.1%}")
    
    # Save results
    save_backtest_results(results_df, metrics, strategy_metrics, symbol)
    
    # Generate visualizations
    generate_visualizations(results_df, strategy_metrics, symbol)
    
    return results_df, metrics, strategy_metrics


def compute_metrics(results_df):
    """
    Compute evaluation metrics
    
    Args:
        results_df: DataFrame with prediction results
        
    Returns:
        Dictionary with metrics
    """
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    
    y_true = results_df['actual_price']
    y_pred = results_df['predicted_price']
    
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    
    # Directional accuracy
    correct_directions = results_df['direction_correct'].sum()
    total = len(results_df)
    directional_accuracy = (correct_directions / total) * 100
    
    metrics = {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'R2': float(r2),
        'Directional Accuracy': float(directional_accuracy),
        'Total Predictions': int(total)
    }
    
    return metrics


def compute_strategy_metrics(results_df):
    """
    Compute trading strategy metrics
    
    Args:
        results_df: DataFrame with prediction results
        
    Returns:
        Dictionary with strategy metrics
    """
    # Cumulative returns
    results_df['strategy_equity_curve'] = (1 + results_df['strategy_return']).cumprod()
    results_df['buy_hold_equity_curve'] = (1 + results_df['buy_hold_return']).cumprod()
    
    # Total returns
    total_strategy_return = results_df['strategy_equity_curve'].iloc[-1] - 1
    buy_hold_return = results_df['buy_hold_equity_curve'].iloc[-1] - 1
    
    # Max Drawdown
    strategy_peak = results_df['strategy_equity_curve'].cummax()
    strategy_drawdown = (results_df['strategy_equity_curve'] - strategy_peak) / strategy_peak
    max_drawdown = strategy_drawdown.min()
    
    # Sharpe Ratio (assuming risk-free rate = 0)
    if results_df['strategy_return'].std() > 0:
        sharpe_ratio = (results_df['strategy_return'].mean() / results_df['strategy_return'].std()) * np.sqrt(252)
    else:
        sharpe_ratio = 0
    
    # Trade Frequency
    total_days = len(results_df)
    number_of_trades = (results_df['position'] != 0).sum()
    trade_frequency = number_of_trades / total_days
    
    strategy_metrics = {
        'Total Strategy Return': float(total_strategy_return),
        'Buy and Hold Return': float(buy_hold_return),
        'Max Drawdown': float(max_drawdown),
        'Sharpe Ratio': float(sharpe_ratio),
        'Trade Frequency': float(trade_frequency)
    }
    
    return strategy_metrics


def save_backtest_results(results_df, metrics, strategy_metrics, symbol):
    """
    Save backtest results to disk
    
    Args:
        results_df: DataFrame with prediction results
        metrics: Dictionary with metrics
        strategy_metrics: Dictionary with strategy metrics
        symbol: Stock symbol
    """
    # Create output directory
    output_dir = os.path.join(RESULTS_DIR, 'backtest')
    os.makedirs(output_dir, exist_ok=True)
    
    # Save CSV
    csv_path = os.path.join(output_dir, 'backtest_results.csv')
    results_df.to_csv(csv_path, index=False)
    print(f"\nResults saved to: {csv_path}")
    
    # Save metrics
    metrics_path = os.path.join(output_dir, 'backtest_metrics.json')
    all_metrics = {**metrics, **strategy_metrics}
    with open(metrics_path, 'w') as f:
        json.dump(all_metrics, f, indent=4)
    print(f"Metrics saved to: {metrics_path}")
    
    # Save strategy metrics separately
    strategy_metrics_path = os.path.join(output_dir, 'strategy_metrics.json')
    with open(strategy_metrics_path, 'w') as f:
        json.dump(strategy_metrics, f, indent=4)
    print(f"Strategy metrics saved to: {strategy_metrics_path}")


def generate_visualizations(results_df, strategy_metrics, symbol):
    """
    Generate visualization plots
    
    Args:
        results_df: DataFrame with prediction results
        strategy_metrics: Dictionary with strategy metrics
        symbol: Stock symbol
    """
    import matplotlib.pyplot as plt
    
    output_dir = os.path.join(RESULTS_DIR, 'backtest')
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Actual vs Predicted Price
    plt.figure(figsize=(12, 6))
    plt.plot(results_df['date'], results_df['actual_price'], label='Actual', alpha=0.7)
    plt.plot(results_df['date'], results_df['predicted_price'], label='Predicted', alpha=0.7)
    plt.title(f'Backtest: Actual vs Predicted Prices ({symbol})')
    plt.xlabel('Date')
    plt.ylabel('Stock Price')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'actual_vs_predicted.png'), dpi=150)
    plt.close()
    print(f"Plot saved: actual_vs_predicted.png")
    
    # 2. Error Distribution
    plt.figure(figsize=(10, 6))
    plt.hist(results_df['error'], bins=50, edgecolor='black', alpha=0.7)
    plt.axvline(x=0, color='r', linestyle='--', label='Zero Error')
    plt.axvline(x=results_df['error'].mean(), color='g', linestyle='--', label=f'Mean Error: {results_df["error"].mean():.2f}')
    plt.title('Prediction Error Distribution')
    plt.xlabel('Error (Predicted - Actual)')
    plt.ylabel('Frequency')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'error_distribution.png'), dpi=150)
    plt.close()
    print(f"Plot saved: error_distribution.png")
    
    # 3. Direction Accuracy
    correct = results_df['direction_correct'].sum()
    incorrect = len(results_df) - correct
    
    plt.figure(figsize=(8, 6))
    plt.bar(['Correct', 'Incorrect'], [correct, incorrect], color=['green', 'red'], alpha=0.7)
    accuracy = (correct / len(results_df)) * 100
    plt.title(f'Directional Prediction Accuracy: {accuracy:.1f}%')
    plt.ylabel('Number of Predictions')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'direction_accuracy.png'), dpi=150)
    plt.close()
    print(f"Plot saved: direction_accuracy.png")
    
    # 4. Equity Curve
    plt.figure(figsize=(12, 6))
    plt.plot(results_df['date'], results_df['strategy_equity_curve'], label='Strategy', linewidth=2)
    plt.plot(results_df['date'], results_df['buy_hold_equity_curve'], label='Buy & Hold', linewidth=2)
    plt.axhline(y=1, color='gray', linestyle='--', alpha=0.5)
    plt.title(f'Strategy Performance vs Buy and Hold ({symbol})')
    plt.xlabel('Date')
    plt.ylabel('Cumulative Return')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'equity_curve.png'), dpi=150)
    plt.close()
    print(f"Plot saved: equity_curve.png")


if __name__ == "__main__":
    # Test backtesting
    print("Testing backtest module...")
    results, metrics, strategy_metrics = run_backtest(
        model_path='models/trained_model.pkl',
        symbol='AAPL',
        start_date='2023-01-01',
        end_date='2024-01-01',
        retrain=False
    )
    print("\nTest complete!")
