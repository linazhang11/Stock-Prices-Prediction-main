'use client';

import React, { useState, useEffect } from 'react';
import { useApp } from '@/components/AppContext';
import { DashboardLayout } from './DashboardLayout';
import { fetchMarketData } from '@/lib/api';
import { StockData } from '@/types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { Card } from '@/components/ui/card';

export default function MarketDashboard() {
  const { selectedStock } = useApp();
  const [data, setData] = useState<StockData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, [selectedStock]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      console.log(`Loading market data for ${selectedStock}...`);
      const marketData = await fetchMarketData(selectedStock, '1d');
      console.log(`Loaded ${marketData.length} data points`);
      setData(marketData);
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to load data';
      console.error('Error loading market data:', errorMsg);
      setError(errorMsg);
      setData([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-96">
          <p className="text-slate-400">Loading market data for {selectedStock}...</p>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-96">
          <div className="text-center">
            <div className="mb-4">
              <p className="text-2xl mb-2">📊</p>
              <p className="text-lg text-slate-300 mb-2">Stock ticker <span className="font-semibold text-white">{selectedStock}</span> does not exist</p>
              <p className="text-sm text-slate-400">Please select another stock to view</p>
            </div>
            <button
              onClick={loadData}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Retry
            </button>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  if (data.length === 0) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-96">
          <div className="text-center">
            <p className="text-2xl mb-2">📊</p>
            <p className="text-lg text-slate-300">Stock ticker <span className="font-semibold text-white">{selectedStock}</span> does not exist</p>
            <p className="text-sm text-slate-400 mt-2">Please select another stock to view</p>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  const latestPrice = data.length > 0 ? data[data.length - 1].close : 0;
  const previousPrice = data.length > 1 ? data[data.length - 2].close : latestPrice;
  const change = latestPrice - previousPrice;
  const changePct = previousPrice !== 0 ? (change / previousPrice) * 100 : 0;

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header Stats */}
        <div className="grid grid-cols-4 gap-4">
          <Card className="p-4 bg-slate-800 border-slate-700">
            <p className="text-sm text-slate-400">Current Price</p>
            <p className="text-2xl font-bold text-white mt-2">${latestPrice.toFixed(2)}</p>
          </Card>
          <Card className="p-4 bg-slate-800 border-slate-700">
            <p className="text-sm text-slate-400">Change</p>
            <p className={`text-2xl font-bold mt-2 ${change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              ${change.toFixed(2)}
            </p>
          </Card>
          <Card className="p-4 bg-slate-800 border-slate-700">
            <p className="text-sm text-slate-400">Change %</p>
            <p className={`text-2xl font-bold mt-2 ${changePct >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {changePct.toFixed(2)}%
            </p>
          </Card>
          <Card className="p-4 bg-slate-800 border-slate-700">
            <p className="text-sm text-slate-400">Data Points</p>
            <p className="text-2xl font-bold text-white mt-2">{data.length}</p>
          </Card>
        </div>

        {/* Price Chart */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Price History</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
              <XAxis dataKey="date" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
                labelStyle={{ color: '#e2e8f0' }}
              />
              <Legend />
              <Line type="monotone" dataKey="close" stroke="#3b82f6" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Volume Chart */}
        <Card className="p-6 bg-slate-800 border-slate-700">
          <h2 className="text-lg font-semibold text-white mb-4">Trading Volume</h2>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
              <XAxis dataKey="date" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
                labelStyle={{ color: '#e2e8f0' }}
              />
              <Bar dataKey="volume" fill="#8b5cf6" />
            </BarChart>
          </ResponsiveContainer>
        </Card>
      </div>
    </DashboardLayout>
  );
}
