# Stock Price Prediction Using Machine Learning

An end-to-end machine learning pipeline to predict stock closing prices using historical data from Kaggle and real-time data from Yahoo Finance API.

## Project Overview

This project includes both a Python backend for ML model training and a React/Next.js frontend dashboard.

## Data Sources

| Purpose | Source | Description |
|---------|--------|-------------|
| Model Training | Kaggle (sherrytp/stock-prices-5y) | Historical stock data for training and validation |
| Real-Time Prediction | Yahoo Finance API | Latest stock data for next-day price prediction |

## Project Structure

```
stock-price-prediction/
├── data/
│   ├── raw/
│   │   └── stocks.csv          # Historical data from Kaggle
│   └── processed/
│       └── stocks_processed.csv # Preprocessed data
├── notebooks/
│   └── eda.ipynb              # Exploratory Data Analysis
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── data_loader.py         # Load historical CSV data
│   ├── kaggle_data_loader.py  # Download data from Kaggle
│   ├── preprocessing.py       # Data preprocessing
│   ├── feature_engineering.py # Feature engineering
│   ├── train_model.py         # Model training
│   ├── evaluate_model.py      # Model evaluation
│   ├── fetch_api_data.py      # Yahoo Finance (real-time only)
│   ├── predict_latest.py      # Next-day prediction
│   ├── api_server.py          # Flask API server
│   └── backtest.py            # Historical backtesting
├── frontend/
│   ├── app/
│   │   ├── page.tsx           # Market Dashboard
│   │   ├── prediction/        # Prediction page
│   │   ├── backtesting/       # Backtesting page
│   │   └── analytics/         # Model Analytics page
│   ├── components/            # React components
│   ├── lib/                   # Utility functions
│   └── package.json
├── models/
│   └── trained_model.pkl      # Trained model
├── results/
│   ├── figures/               # Visualization
│   ├── metrics.json          # Evaluation metrics
│   └── backtest/             # Backtest results
├── main.py                    # Main program
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Installation

### Python Backend
```bash
pip install -r requirements.txt
```

### Frontend Dashboard
```bash
cd frontend
npm install
```

## Usage

### Backend (Python CLI)

#### Run Full Pipeline (Train + Predict)
```bash
python main.py
```

#### Train Only
```bash
python main.py --mode train
```

#### Predict Only (requires trained model)
```bash
python main.py --mode predict --symbol AAPL
```

#### Backtesting (requires trained model)
```bash
# Rolling prediction (default)
python main.py --mode backtest --symbol AAPL --start 2023-01-01 --end 2024-01-01

# Walk-Forward Retraining
python main.py --mode backtest --symbol AAPL --start 2025-01-01 --end 2026-01-01 --retrain
```

#### Run EDA Notebook
```bash
jupyter notebook notebooks/eda.ipynb
```

### Frontend Dashboard

#### Start Development Server
```bash
cd frontend
npm run dev
```

#### Dashboard Pages
- `/` - Market Dashboard (Candlestick chart, indicators)
- `/prediction` - Price Prediction & Metrics
- `/backtesting` - Backtesting Configuration & Results
- `/analytics` - Model Analytics (Feature Importance)

## Features

### Data Preprocessing
- Handle missing values
- Remove duplicates
- Sort by date

### Feature Engineering
- Lag features (1, 2, 3, 5, 7 days)
- Moving averages (MA7, MA30)
- Price change features
- Volume features
- Technical indicators (RSI, MACD, Bollinger Bands)

### Models
- Random Forest Regressor
- XGBoost (optional)
- Linear Regression (optional)

### Evaluation Metrics
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² Score
- MAPE (Mean Absolute Percentage Error)

### Backtesting
- Rolling predictions on historical data
- Walk-Forward Retraining (optional)
- MAE, RMSE, R² metrics
- Directional Accuracy
- Trading Strategy Simulation
- Equity Curve Visualization
- Strategy Metrics (Sharpe Ratio, Max Drawdown)

## Backtest Results

Backtest generates the following files in `results/backtest/`:
- `backtest_results.csv` - Detailed predictions
- `backtest_metrics.json` - Evaluation metrics
- `strategy_metrics.json` - Strategy performance metrics
- `actual_vs_predicted.png` - Actual vs Predicted chart
- `error_distribution.png` - Prediction error histogram
- `direction_accuracy.png` - Direction prediction accuracy
- `equity_curve.png` - Strategy vs Buy & Hold equity curve

## Pipeline Flow

```
Kaggle Dataset (Historical) → Data Loading → Preprocessing → Feature Engineering
                                                                  ↓
                                                       Model Training (80/20 split)
                                                                  ↓
                                                    Evaluation (MAE, RMSE, R²)
                                                                  ↓
                                                    Saved Model (joblib)
                                                                  ↓
Yahoo Finance API (Real-Time) → Fetch Latest → Feature Engineering → Prediction
```

## Quick Start

For detailed setup instructions, see [SETUP.md](SETUP.md)

### One-Command Start (Windows)

```bash
start.bat
```

This will automatically:
1. Check Python and Node.js
2. Install all dependencies
3. Start backend API server (port 5000)
4. Start frontend dev server (port 3000)

## License

MIT License
