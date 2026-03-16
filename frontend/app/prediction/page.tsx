'use client';

import React, { useState, useEffect } from 'react';
import { useApp } from '@/components/AppContext';
import { DashboardLayout } from '../DashboardLayout';
import { fetchPrediction, fetchPredictionMetrics } from '@/lib/api';
import { Prediction, PredictionMetrics } from '@/types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export default function PredictionPage() {
  const { selectedStock } = useApp();
  const [horizon, setHorizon] = useState(1);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const horizonOptions = [
    { value: 1, label: 'Next 1 Day' },
    { value: 3, label: 'Next 3 Days' },
    { value: 7, label: 'Next 7 Days' },
  ];

  useEffect(() => {
    loadPredictions();
  }, [selectedStock, horizon]);

  const loadPredictions = async () => {
    try {
      setLoading(true);
      setError(null);
      const [predData, metricsData] = await Promise.all([
        fetchPrediction(selectedStock, horizon),
        fetchPredictionMetrics(selectedStock),
      ]);
      setPredictions(predData);
      setMetrics(metricsData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load predictions');
      setMetrics(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Controls */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Prediction Horizon</h2>
          <div className="flex gap-3">
            {horizonOptions.map((option) => (
              <Button
                key={option.value}
                onClick={() => setHorizon(option.value)}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  horizon === option.value
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
              >
                {option.label}
              </Button>
            ))}
          </div>
          <p className="text-sm text-slate-400 mt-4">
            💡 Dates are calculated relative to the last trading day. For example, if today is 2026-03-16 (Monday),
            "Next 1 Day" predicts for 2026-03-17 (Tuesday), "Next 3 Days" predicts for 2026-03-17 to 2026-03-19.
          </p>
        </Card>

        {/* Predictions Table */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Predictions</h2>
          {loading ? (
            <p className="text-slate-400">Loading predictions...</p>
          ) : error ? (
            <div className="text-center py-8">
              <p className="text-2xl mb-2">🔮</p>
              <p className="text-lg text-slate-300 mb-2">Stock ticker <span className="font-semibold text-white">{selectedStock}</span> does not exist</p>
              <p className="text-sm text-slate-400">Please select another stock to make predictions</p>
            </div>
          ) : predictions.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-700">
                    <th className="text-left py-3 px-4 text-slate-300">Date</th>
                    <th className="text-right py-3 px-4 text-slate-300">Predicted Price</th>
                    <th className="text-right py-3 px-4 text-slate-300">Change</th>
                    <th className="text-right py-3 px-4 text-slate-300">Change %</th>
                  </tr>
                </thead>
                <tbody>
                  {predictions.map((pred, idx) => (
                    <tr key={idx} className="border-b border-slate-700 hover:bg-slate-700/50">
                      <td className="py-3 px-4 text-white">{pred.date}</td>
                      <td className="text-right py-3 px-4 text-white font-semibold">
                        ${pred.predictedPrice.toFixed(2)}
                      </td>
                      <td className={`text-right py-3 px-4 font-semibold ${
                        (pred.change || 0) >= 0 ? 'text-green-400' : 'text-red-400'
                      }`}>
                        ${(pred.change || 0).toFixed(2)}
                      </td>
                      <td className={`text-right py-3 px-4 font-semibold ${
                        (pred.changePct || 0) >= 0 ? 'text-green-400' : 'text-red-400'
                      }`}>
                        {(pred.changePct || 0).toFixed(2)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-slate-400">No predictions available</p>
          )}
        </Card>

        {/* Metrics */}
        {metrics && (
          <div className="grid grid-cols-4 gap-4">
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">MAE</p>
              <p className="text-2xl font-bold text-white mt-2">
                {((metrics.mae ?? metrics.MAE ?? 0) as number).toFixed(2)}
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">RMSE</p>
              <p className="text-2xl font-bold text-white mt-2">
                {((metrics.rmse ?? metrics.RMSE ?? 0) as number).toFixed(2)}
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">R²</p>
              <p className="text-2xl font-bold text-white mt-2">
                {((metrics.r2 ?? metrics.R2 ?? 0) as number).toFixed(4)}
              </p>
            </Card>
            <Card className="p-4 bg-slate-800 border-slate-700">
              <p className="text-sm text-slate-400">Directional Accuracy</p>
              <p className="text-2xl font-bold text-white mt-2">
                {((metrics.directionalAccuracy ?? metrics['Directional Accuracy'] ?? 0) as number).toFixed(1)}%
              </p>
            </Card>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
