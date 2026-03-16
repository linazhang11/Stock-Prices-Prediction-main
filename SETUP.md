# Stock Price Prediction System - Complete Setup Guide

## Project Overview

This is a complete stock price prediction and backtesting system that includes:
- **Backend**: Python Flask API Server
- **Frontend**: React + Next.js Dashboard
- **Machine Learning**: Random Forest model for price prediction

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   React Frontend                         │
│  (Market Dashboard, Prediction, Backtesting, Analytics) │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
┌────────────────────▼────────────────────────────────────┐
│              Flask API Server (Port 5000)               │
│  - /api/stocks          - Get all stock symbols         │
│  - /api/market-data     - Get market data               │
│  - /api/predict         - Get price predictions         │
│  - /api/backtest        - Run backtesting               │
│  - /api/trades          - Get trade logs                │
│  - /api/feature-importance - Get feature importance    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│           Python Backend (src/)                         │
│  - Data loading and preprocessing                       │
│  - Feature engineering                                  │
│  - Model training and prediction                        │
│  - Backtesting engine                                   │
└─────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- pip and npm

### 1. Install Backend Dependencies

```bash
cd "Stock-Prices-Prediction-main"
pip install -r requirements.txt
pip install flask flask-cors
```

### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
```

### 3. Start Backend API Server

Run from project root:

```bash
python src/api_server.py
```

Server will start at `http://localhost:5000`

### 4. Start Frontend Development Server

Run from `frontend` directory:

```bash
npm run dev
```

Frontend will start at `http://localhost:3000`

## Features

### 1. Market Dashboard

- Display real-time stock price data
- Price trend chart
- Trading volume chart
- Key metrics (current price, change percentage, etc.)

**Usage**:
1. Select stock from top bar
2. View price history and volume

### 2. Prediction

- Support 1-day, 3-day, 7-day predictions
- **Time Calculation Logic**:
  - Prediction dates are calculated relative to the last trading day
  - Automatically skip weekends
  - Example: If today is 2026-03-16 (Monday):
    - "Next 1 Day" → 2026-03-17 (Tuesday)
    - "Next 3 Days" → 2026-03-17, 2026-03-18, 2026-03-19
    - "Next 7 Days" → 2026-03-17 to 2026-03-23

**Usage**:
1. Select prediction time range (1/3/7 days)
2. View predicted prices and changes
3. View model performance metrics (MAE, RMSE, R², directional accuracy)

### 3. Backtesting

- Test trading strategies on historical data
- Support custom date ranges
- Support Walk-Forward Retraining
- Display strategy returns vs buy-and-hold returns

**Usage**:
1. Select backtest start and end dates
2. Choose whether to enable Walk-Forward Retraining
3. Click "Run Backtest"
4. View:
   - Equity curve
   - Performance metrics (returns, max drawdown, Sharpe ratio, etc.)
   - Trade logs (all buy/sell signals)

### 4. Model Analytics

- Display feature importance ranking
- Model configuration information
- Help understand how the model makes decisions

## Frontend Features

### Stock Selector

- Automatically load all stocks from CSV file
- Dropdown menu shows all available stocks
- Auto-update all page data when stock is selected

### Time Selection

#### Prediction Page
- Select prediction time range (1/3/7 days)
- Automatically calculate dates relative to last trading day
- Skip weekends

#### Backtesting Page
- Date picker for backtest time range
- Support any historical date range
- Walk-Forward Retraining option

## Backend API Reference

### GET /api/stocks
Get all available stock symbols

**Response**:
```json
{
  "stocks": ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", ...]
}
```

### GET /api/market-data
Get market data

**Parameters**:
- `symbol`: Stock symbol (e.g., AAPL)
- `interval`: Time interval (1d, 1h, 15m, etc.)

**Response**:
```json
[
  {
    "date": "2026-03-16",
    "open": 150.5,
    "high": 152.3,
    "low": 150.2,
    "close": 151.8,
    "volume": 1000000
  },
  ...
]
```

### GET /api/predict
Get price predictions

**Parameters**:
- `symbol`: Stock symbol
- `horizon`: Number of days to predict (1, 3, or 7)

**Response**:
```json
{
  "symbol": "AAPL",
  "lastDate": "2026-03-16",
  "lastClose": 151.8,
  "horizon": 3,
  "predictions": [
    {
      "date": "2026-03-17",
      "predictedPrice": 152.5,
      "change": 0.7,
      "changePct": 0.46
    },
    ...
  ]
}
```

### POST /api/backtest
Run backtest

**Request Body**:
```json
{
  "symbol": "AAPL",
  "startDate": "2023-01-01",
  "endDate": "2024-01-01",
  "retrain": false
}
```

**Response**:
```json
{
  "symbol": "AAPL",
  "startDate": "2023-01-01",
  "endDate": "2024-01-01",
  "results": [
    {
      "date": "2023-01-03",
      "predictedPrice": 150.5,
      "actualPrice": 151.2,
      "strategyReturn": 0.005,
      "buyHoldReturn": 0.005,
      ...
    },
    ...
  ],
  "metrics": {
    "Total Strategy Return": 0.15,
    "Buy and Hold Return": 0.12,
    "Max Drawdown": -0.08,
    "Sharpe Ratio": 1.5,
    ...
  }
}
```

## Time Calculation Logic

### Prediction Date Calculation

The system implements this in `src/api_server.py` in the `calculate_prediction_dates()` function:

```python
def calculate_prediction_dates(base_date, horizon_days):
    """
    Calculate prediction dates relative to the last trading day
    
    Args:
        base_date: Last trading day (datetime)
        horizon_days: Number of days to predict (1, 3, 7)
    
    Returns:
        List of prediction dates
    """
    dates = []
    current_date = base_date + timedelta(days=1)
    
    for i in range(horizon_days):
        # Skip weekends (5=Saturday, 6=Sunday)
        while current_date.weekday() >= 5:
            current_date += timedelta(days=1)
        dates.append(current_date)
        current_date += timedelta(days=1)
    
    return dates
```

**Example**:
- Last trading day: 2026-03-16 (Monday)
- Next 1 Day: 2026-03-17 (Tuesday)
- Next 3 Days: 2026-03-17, 2026-03-18, 2026-03-19
- Next 7 Days: 2026-03-17 to 2026-03-23 (skip weekends)

## Backtesting Logic

### Trading Strategy

Backtesting uses the following strategy:

1. **Threshold Check**: Predicted return > 0.3% or < -0.3%
2. **Trend Filter**: Use MA(30) as trend indicator
3. **Signal Generation**:
   - If predicted return > 0.3% and price > MA(30) → Long
   - If predicted return < -0.3% and price < MA(30) → Short
   - Otherwise → No trade

### Walk-Forward Retraining

When enabled, the system:
- Retrain model for each prediction point
- Use all data before that point as training set
- More realistic simulation of actual trading
- But takes longer to compute

## Troubleshooting

### Issue 1: Frontend Cannot Connect to Backend

**Symptom**: Frontend shows "Failed to fetch" error

**Solution**:
1. Ensure backend server is running at `http://localhost:5000`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check firewall settings

### Issue 2: No Stock Data

**Symptom**: Stock dropdown is empty

**Solution**:
1. Ensure `data/raw/stocks.csv` exists
2. CSV must contain `Name` column
3. Check backend logs for errors

### Issue 3: Prediction Failed

**Symptom**: Prediction page shows error

**Solution**:
1. Ensure model is trained: `python main.py --mode train`
2. Check if `models/trained_model.pkl` exists
3. Check backend logs for detailed errors

### Issue 4: Backtest is Slow

**Symptom**: Backtest takes a long time

**Solution**:
1. Disable Walk-Forward Retraining (faster but less accurate)
2. Reduce backtest time range
3. Use a more powerful computer

## Development Guide

### Add New Stock

1. Add new row to `data/raw/stocks.csv`
2. Frontend will automatically load new stock

### Modify Prediction Time Range

Edit `horizonOptions` in `frontend/app/prediction/page.tsx`:

```typescript
const horizonOptions = [
  { value: 1, label: 'Next 1 Day' },
  { value: 3, label: 'Next 3 Days' },
  { value: 7, label: 'Next 7 Days' },
  { value: 14, label: 'Next 14 Days' },  // New
];
```

### Modify Trading Strategy

Edit strategy parameters in `src/backtest.py`:

```python
THRESHOLD = 0.003  # Change to 0.005 for 0.5%
```

## Performance Optimization Tips

1. **Caching**: Cache market data on frontend to reduce API calls
2. **Pagination**: Use pagination for large backtest results
3. **Async Processing**: Use background task queue for long-running backtests
4. **Database**: Use database to store historical results instead of CSV

## License

MIT License

## Support

If you encounter issues, check:
1. Backend logs (terminal output)
2. Frontend browser console (F12)
3. Network requests (Browser DevTools → Network)
