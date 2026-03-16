'use client';

import React, { useState, useEffect } from 'react';
import { useApp } from '@/components/AppContext';
import { DashboardLayout } from '../DashboardLayout';
import { fetchFeatureImportance } from '@/lib/api';
import { FeatureImportance } from '@/types';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Card } from '@/components/ui/card';

export default function AnalyticsPage() {
  const { selectedStock } = useApp();
  const [features, setFeatures] = useState<FeatureImportance[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadFeatures = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await fetchFeatureImportance(selectedStock);
        setFeatures(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load features');
      } finally {
        setLoading(false);
      }
    };

    loadFeatures();
  }, [selectedStock]);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Model Analytics</h1>
          <p className="text-slate-400">Understand model behavior and feature importance for {selectedStock}</p>
        </div>

        {/* Feature Importance */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Feature Importance</h2>
          {loading ? (
            <p className="text-slate-400">Loading features...</p>
          ) : error ? (
            <div className="text-center py-8">
              <p className="text-2xl mb-2">📊</p>
              <p className="text-lg text-slate-300 mb-2">Stock ticker <span className="font-semibold text-white">{selectedStock}</span> does not exist</p>
              <p className="text-sm text-slate-400">Please select another stock to view analytics</p>
            </div>
          ) : features.length > 0 ? (
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={features}>
                <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
                <XAxis dataKey="feature" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
                  labelStyle={{ color: '#e2e8f0' }}
                />
                <Bar dataKey="importance" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-slate-400">No feature importance data available</p>
          )}
        </Card>

        {/* Model Info */}
        {!error && (
          <Card className="p-6 bg-slate-800 border-slate-700">
            <h2 className="text-lg font-semibold text-white mb-4">Model Information</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-slate-400">Model Type</p>
                <p className="text-lg font-semibold text-white mt-1">Random Forest Regressor</p>
              </div>
              <div>
                <p className="text-sm text-slate-400">Number of Estimators</p>
                <p className="text-lg font-semibold text-white mt-1">100</p>
              </div>
              <div>
                <p className="text-sm text-slate-400">Max Depth</p>
                <p className="text-lg font-semibold text-white mt-1">10</p>
              </div>
              <div>
                <p className="text-sm text-slate-400">Features Used</p>
                <p className="text-lg font-semibold text-white mt-1">{features.length}</p>
              </div>
            </div>
          </Card>
        )}

        {/* Feature List */}
        {features.length > 0 && !error && (
          <Card className="p-6 bg-slate-800 border-slate-700">
            <h2 className="text-lg font-semibold text-white mb-4">Top Features</h2>
            <div className="space-y-2">
              {features.map((feature, idx) => (
                <div key={idx} className="flex items-center justify-between p-3 bg-slate-700/50 rounded-lg">
                  <span className="text-white font-medium">{feature.feature}</span>
                  <div className="flex items-center gap-3">
                    <div className="w-32 bg-slate-600 rounded-full h-2">
                      <div
                        className="bg-blue-500 h-2 rounded-full"
                        style={{
                          width: `${(feature.importance / Math.max(...features.map(f => f.importance))) * 100}%`,
                        }}
                      />
                    </div>
                    <span className="text-slate-300 text-sm w-16 text-right">
                      {(feature.importance * 100).toFixed(2)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
}
