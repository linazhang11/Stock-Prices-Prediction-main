'use client';

import React, { useState } from 'react';
import { useApp } from '@/components/AppContext';
import { DashboardLayout } from '../DashboardLayout';
import { runBacktest, fetchTrades } from '@/lib/api';
import { BacktestConfig, BacktestResult, BacktestMetrics, Trade } from '@/types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export default function BacktestingPage() {
  const { selectedStock } = useApp();
  const [startDate, setStartDate] = useState('2023-01-01');
  const [endDate, setEndDate] = useState('2024-01-01');
  const [retrain, setRetrain] = useState(false);
  const [results, setResults] = useState<BacktestResult[]>([]);
  const [metrics, setMetrics] = useState<BacktestMetrics | null>(null);
  const [trades, setTrades] = useState<Trade[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRunBacktest = async () => {
    try {
      setLoading(true);
      setError(null);

      const config: BacktestConfig = {
        symbol: selectedStock,
        startDate,
        endDate,
        retrain,
      };

      const { results: backTestResults, metrics: backTestMetrics } = await runBacktest(config);
      setResults(backTestResults);
      setMetrics(backTestMetrics);

      // Fetch trades
      const tradesData = await fetchTrades(selectedStock);
      setTrades(tradesData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run backtest');
    } finally {
      setLoading(false);
    }
  };

  // Prepare chart data
  const chartData = results.map((r) => ({
    date: r.date,
    strategyEquity: r.strategyEquityCurve || 1,
    buyHoldEquity: r.buyHoldEquityCurve || 1,
  }));

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Configuration */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Backtest Configuration</h2>
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div>
              <label className="block text-sm text-slate-300 mb-2">Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="w-full bg-slate-700 text-white px-4 py-2 rounded-lg border border-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm text-slate-300 mb-2">End Date</label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="w-full bg-slate-700 text-white px-4 py-2 rounded-lg border border-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div className="flex items-end">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={retrain}
                  onChange={(e) => setRetrain(e.target.checked)}
                  className="w-4 h-4"
                />
                <span className="text-sm text-slate-300">Walk-Forward Retraining</span>
              </label>
            </div>
          </div>
          <Button
            onClick={handleRunBacktest}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 rounded-lg transition-colors disabled:opacity-50"
          >
            {loading ? 'Running Backtest...' : 'Run Backtest'}
          </Button>
          <p className="text-sm text-slate-400 mt-4">
            💡 Select a date range to backtest the model. Walk-Forward Retraining will retrain the model for each prediction,
            which is more realistic but slower.
          </p>
        </Card>

        {error && (
          <Card className="p-6 bg-slate-800 border-slate-700">
            <div className="text-center py-8">
              <p className="text-2xl mb-2">📈</p>
              <p className="text-lg text-slate-300 mb-2">Stock ticker <span className="font-semibold text-white">{selectedStock}</span> does not exist</p>
              <p className="text-sm text-slate-400">Please select another stock to run backtest</p>
            </div>
          </Card>
        )}

        {/* Equity Curve */}
        {results.length > 0 && (
          <Card className="p-6 bg-slate-800 border-slate-700">
            <h2 className="text-lg font-semibold text-white mb-4">Equity Curve</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
                <XAxis dataKey="date" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
                  labelStyle={{ color: '#e2e8f0' }}
                />
                <Legend />
                <Line type="monotone" dataKey="strategyEquity" stroke="#3b82f6" name="Strategy" dot={false} />
                <Line type="monotone" dataKey="buyHoldEquity" stroke="#8b5cf6" name="Buy & Hold" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        )}

        {/* Metrics */}
        {metrics && (
          <div className="grid grid-cols-3 gap-4">
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Strategy Return</p>
              <p className={`text-2xl font-bold mt-2 ${
                (metrics['Total Strategy Return'] || metrics.totalStrategyReturn || 0) >= 0
                  ? 'text-green-400'
                  : 'text-red-400'
              }`}>
                {((metrics['Total Strategy Return'] || metrics.totalStrategyReturn || 0) * 100).toFixed(2)}%
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Buy & Hold Return</p>
              <p className={`text-2xl font-bold mt-2 ${
                (metrics['Buy and Hold Return'] || metrics.buyAndHoldReturn || 0) >= 0
                  ? 'text-green-400'
                  : 'text-red-400'
              }`}>
                {((metrics['Buy and Hold Return'] || metrics.buyAndHoldReturn || 0) * 100).toFixed(2)}%
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Max Drawdown</p>
              <p className="text-2xl font-bold text-red-400 mt-2">
                {((metrics['Max Drawdown'] || metrics.maxDrawdown || 0) * 100).toFixed(2)}%
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Sharpe Ratio</p>
              <p className="text-2xl font-bold text-white mt-2">
                {(metrics['Sharpe Ratio'] || metrics.sharpeRatio || 0).toFixed(2)}
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Directional Accuracy</p>
              <p className="text-2xl font-bold text-white mt-2">
                {(metrics['Directional Accuracy'] || metrics.directionalAccuracy || 0).toFixed(1)}%
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Trade Frequency</p>
              <p className="text-2xl font-bold text-white mt-2">
                {((metrics['Trade Frequency'] || metrics.tradeFrequency || 0) * 100).toFixed(1)}%
              </p>
            </Card>
          </div>
        )}

        {/* Trades Table */}
        {trades.length > 0 && (
          <Card className="p-6 bg-slate-800 border-slate-700">
            <h2 className="text-lg font-semibold text-white mb-4">Trade Log</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-700">
                    <th className="text-left py-3 px-4 text-slate-300">Date</th>
                    <th className="text-left py-3 px-4 text-slate-300">Signal</th>
                    <th className="text-right py-3 px-4 text-slate-300">Entry Price</th>
                    <th className="text-right py-3 px-4 text-slate-300">Exit Price</th>
                    <th className="text-right py-3 px-4 text-slate-300">Return</th>
                    <th className="text-left py-3 px-4 text-slate-300">Type</th>
                  </tr>
                </thead>
                <tbody>
                  {trades.map((trade, idx) => (
                    <tr key={idx} className="border-b border-slate-700 hover:bg-slate-700/50">
                      <td className="py-3 px-4 text-white">{trade.date}</td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-1 rounded text-xs font-semibold ${
                          trade.signal === 'BUY' || trade.signal === 'SHORT'
                            ? 'bg-green-900/30 text-green-400'
                            : 'bg-red-900/30 text-red-400'
                        }`}>
                          {trade.signal}
                        </span>
                      </td>
                      <td className="text-right py-3 px-4 text-white">${trade.entryPrice.toFixed(2)}</td>
                      <td className="text-right py-3 px-4 text-white">${trade.exitPrice.toFixed(2)}</td>
                      <td className={`text-right py-3 px-4 font-semibold ${
                        trade.return >= 0 ? 'text-green-400' : 'text-red-400'
                      }`}>
                        {(trade.return * 100).toFixed(2)}%
                      </td>
                      <td className="py-3 px-4 text-white">{trade.positionType}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
}
