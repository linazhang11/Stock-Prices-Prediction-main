export interface StockData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface Indicator {
  date: string;
  value: number;
}

export interface Prediction {
  date: string;
  predictedPrice: number;
  actualPrice?: number;
  change?: number;
  changePct?: number;
}

export interface PredictionMetrics {
  mae: number;
  rmse: number;
  r2: number;
  directionalAccuracy: number;
}

export interface BacktestConfig {
  symbol: string;
  startDate: string;
  endDate: string;
  retrain: boolean;
  threshold?: number;
  tradeDirection?: 'long' | 'long_short';
}

export interface BacktestResult {
  date: string;
  predictedPrice: number;
  actualPrice: number;
  previousClose: number;
  predictedChange: number;
  actualChange: number;
  directionCorrect: boolean;
  error: number;
  position: number;
  actualReturn: number;
  strategyReturn: number;
  buyHoldReturn: number;
  strategyEquityCurve?: number;
  buyHoldEquityCurve?: number;
}

export interface BacktestMetrics {
  MAE?: number;
  RMSE?: number;
  R2?: number;
  'Directional Accuracy'?: number;
  'Total Predictions'?: number;
  'Total Strategy Return'?: number;
  'Buy and Hold Return'?: number;
  'Max Drawdown'?: number;
  'Sharpe Ratio'?: number;
  'Trade Frequency'?: number;
  mae?: number;
  rmse?: number;
  r2?: number;
  directionalAccuracy?: number;
  totalPredictions?: number;
  totalStrategyReturn?: number;
  buyAndHoldReturn?: number;
  maxDrawdown?: number;
  sharpeRatio?: number;
  tradeFrequency?: number;
}

export interface Trade {
  date: string;
  signal: 'BUY' | 'SELL' | 'SHORT' | 'COVER';
  entryPrice: number;
  exitPrice: number;
  return: number;
  positionType: 'LONG' | 'SHORT';
}

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export type TimeFrame = '1m' | '5m' | '15m' | '1h' | '1d' | '1w';

export type StockSymbol = string;
