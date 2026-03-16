"""
Model Evaluation Module for Stock Price Prediction
Evaluate model using MAE, RMSE, and R² metrics
"""

import pandas as pd
import numpy as np
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import METRICS_FILE, FIGURES_DIR
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def calculate_mae(y_true, y_pred):
    """
    Calculate Mean Absolute Error
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        MAE value
    """
    return mean_absolute_error(y_true, y_pred)


def calculate_rmse(y_true, y_pred):
    """
    Calculate Root Mean Squared Error
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        RMSE value
    """
    return np.sqrt(mean_squared_error(y_true, y_pred))


def calculate_r2(y_true, y_pred):
    """
    Calculate R² Score
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        R² value
    """
    return r2_score(y_true, y_pred)


def evaluate_model(model, X_test, y_test):
    """
    Evaluate model using multiple metrics
    
    Args:
        model: Trained model
        X_test: Test features
        y_test: Test target
        
    Returns:
        Dictionary with evaluation metrics
    """
    print("\n--- Evaluating Model ---")
    
    # Make predictions
    y_pred = model.predict(X_test)
    
    # Calculate metrics
    mae = calculate_mae(y_test, y_pred)
    rmse = calculate_rmse(y_test, y_pred)
    r2 = calculate_r2(y_test, y_pred)
    
    # Calculate MAPE (Mean Absolute Percentage Error)
    mape = np.mean(np.abs((y_test - y_pred) / y_test)) * 100
    
    metrics = {
        'MAE': float(mae),
        'RMSE': float(rmse),
        'R2': float(r2),
        'MAPE': float(mape)
    }
    
    print(f"MAE:  {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R²:   {r2:.4f}")
    print(f"MAPE: {mape:.2f}%")
    
    return metrics, y_pred


def save_metrics(metrics, save_path=None):
    """
    Save evaluation metrics to JSON file
    
    Args:
        metrics: Dictionary of metrics
        save_path: Path to save metrics
    """
    if save_path is None:
        save_path = METRICS_FILE
    
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'w') as f:
        json.dump(metrics, f, indent=4)
    
    print(f"\nMetrics saved to: {save_path}")


def plot_predictions(y_test, y_pred, save_path=None):
    """
    Plot actual vs predicted values
    
    Args:
        y_test: True values
        y_pred: Predicted values
        save_path: Path to save plot
    """
    try:
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 6))
        
        # Plot actual vs predicted
        plt.subplot(1, 2, 1)
        plt.plot(y_test.values, label='Actual', alpha=0.7)
        plt.plot(y_pred, label='Predicted', alpha=0.7)
        plt.title('Actual vs Predicted Stock Prices')
        plt.xlabel('Time Index')
        plt.ylabel('Close Price')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Scatter plot
        plt.subplot(1, 2, 2)
        plt.scatter(y_test, y_pred, alpha=0.5)
        plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
        plt.title('Actual vs Predicted Scatter Plot')
        plt.xlabel('Actual Price')
        plt.ylabel('Predicted Price')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Plot saved to: {save_path}")
        
        plt.close()
        
    except ImportError:
        print("Matplotlib not available for plotting")


def plot_feature_importance(model, feature_columns, save_path=None):
    """
    Plot feature importance (for tree-based models)
    
    Args:
        model: Trained model
        feature_columns: List of feature names
        save_path: Path to save plot
    """
    try:
        import matplotlib.pyplot as plt
        
        # Check if model has feature_importances_
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
            
            # Sort by importance
            indices = np.argsort(importances)[::-1][:20]  # Top 20
            
            plt.figure(figsize=(10, 6))
            plt.barh(range(len(indices)), importances[indices])
            plt.yticks(range(len(indices)), [feature_columns[i] for i in indices])
            plt.title('Feature Importance (Top 20)')
            plt.xlabel('Importance')
            plt.tight_layout()
            
            if save_path:
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                plt.savefig(save_path, dpi=150, bbox_inches='tight')
                print(f"Feature importance plot saved to: {save_path}")
            
            plt.close()
        else:
            print("Model does not support feature importance")
            
    except ImportError:
        print("Matplotlib not available for plotting")


def full_evaluation(model, X_test, y_test, feature_columns=None):
    """
    Full evaluation pipeline
    
    Args:
        model: Trained model
        X_test: Test features
        y_test: Test target
        feature_columns: List of feature names (optional)
        
    Returns:
        Dictionary with evaluation metrics
    """
    print("\n" + "="*50)
    print("MODEL EVALUATION")
    print("="*50)
    
    # Evaluate model
    metrics, y_pred = evaluate_model(model, X_test, y_test)
    
    # Save metrics
    save_metrics(metrics)
    
    # Create visualizations
    plot_path = os.path.join(FIGURES_DIR, 'predictions.png')
    plot_predictions(y_test, y_pred, save_path=plot_path)
    
    if feature_columns:
        importance_path = os.path.join(FIGURES_DIR, 'feature_importance.png')
        plot_feature_importance(model, feature_columns, save_path=importance_path)
    
    return metrics


if __name__ == "__main__":
    # Test evaluation
    print("Run main.py to train and evaluate the model")
