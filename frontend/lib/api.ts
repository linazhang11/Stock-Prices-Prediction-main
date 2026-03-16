import {
  StockData,
  StockSymbol,
  TimeFrame,
  Prediction,
  PredictionMetrics,
  BacktestConfig,
  BacktestResult,
  BacktestMetrics,
  Trade,
  FeatureImportance,
} from '@/types';

// 使用环境变量或默认值
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000/api';

console.log('API_BASE:', API_BASE);

export async function fetchStocks(): Promise<string[]> {
  try {
    const url = `${API_BASE}/stocks`;
    console.log('Fetching stocks from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log('Stocks fetched:', data.stocks);
    return data.stocks;
  } catch (error) {
    console.error('Error fetching stocks:', error);
    return ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN'];
  }
}

export async function fetchMarketData(
  symbol: StockSymbol,
  interval: TimeFrame = '1d'
): Promise<StockData[]> {
  try {
    const url = `${API_BASE}/market-data?symbol=${symbol}&interval=${interval}`;
    console.log('Fetching market data from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log(`Market data fetched for ${symbol}:`, data.length, 'records');
    return data;
  } catch (error) {
    console.error('Error fetching market data:', error);
    throw error;
  }
}

export async function fetchPrediction(
  symbol: StockSymbol,
  horizon: number = 1
): Promise<Prediction[]> {
  try {
    const url = `${API_BASE}/predict?symbol=${symbol}&horizon=${horizon}`;
    console.log('Fetching prediction from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log(`Prediction fetched for ${symbol}:`, data.predictions);
    return data.predictions || [];
  } catch (error) {
    console.error('Error fetching prediction:', error);
    throw error;
  }
}

export async function fetchPredictionMetrics(
  symbol: StockSymbol
): Promise<PredictionMetrics> {
  try {
    const url = `${API_BASE}/prediction-metrics?symbol=${symbol}`;
    console.log('Fetching prediction metrics from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log('Prediction metrics fetched:', data);
    return data;
  } catch (error) {
    console.error('Error fetching prediction metrics:', error);
    throw error;
  }
}

export async function runBacktest(
  config: BacktestConfig
): Promise<{ results: BacktestResult[]; metrics: BacktestMetrics }> {
  try {
    const url = `${API_BASE}/backtest`;
    console.log('Running backtest:', url, config);
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(config),
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log('Backtest completed:', data.results.length, 'results');
    return data;
  } catch (error) {
    console.error('Error running backtest:', error);
    throw error;
  }
}

export async function fetchTrades(symbol: StockSymbol): Promise<Trade[]> {
  try {
    const url = `${API_BASE}/trades?symbol=${symbol}`;
    console.log('Fetching trades from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log('Trades fetched:', data);
    return data;
  } catch (error) {
    console.error('Error fetching trades:', error);
    throw error;
  }
}

export async function fetchFeatureImportance(symbol: StockSymbol): Promise<FeatureImportance[]> {
  try {
    const url = `${API_BASE}/feature-importance?symbol=${symbol}`;
    console.log('Fetching feature importance from:', url);
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    console.log('Feature importance fetched:', data);
    return data;
  } catch (error) {
    console.error('Error fetching feature importance:', error);
    throw error;
  }
}
