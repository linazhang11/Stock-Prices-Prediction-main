'use client';

import React, { useState, useEffect } from 'react';
import { useApp } from './AppContext';

export function TopBar() {
  const { selectedStock, setSelectedStock, stocks, loading } = useApp();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="bg-slate-800 border-b border-slate-700 px-6 py-4">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-3">
            <label className="text-sm font-medium text-slate-300">Stock:</label>
            <select
              className="bg-slate-700 text-white px-4 py-2 rounded-lg border border-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500 min-w-[200px]"
              disabled
            >
              <option>Loading...</option>
            </select>
          </div>
          <div className="flex-1" />
          <div className="text-sm text-slate-400">
            Last Updated: Loading...
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 border-b border-slate-700 px-6 py-4">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-3">
          <label className="text-sm font-medium text-slate-300">Stock:</label>
          <select
            value={selectedStock}
            onChange={(e) => setSelectedStock(e.target.value)}
            className="bg-slate-700 text-white px-4 py-2 rounded-lg border border-slate-600 focus:outline-none focus:ring-2 focus:ring-blue-500 min-w-[200px]"
            disabled={loading}
          >
            {loading ? (
              <option>Loading...</option>
            ) : (
              stocks.map((stock) => (
                <option key={stock} value={stock}>
                  {stock}
                </option>
              ))
            )}
          </select>
        </div>

        <div className="flex-1" />

        <div className="text-sm text-slate-400">
          Last Updated: {new Date().toLocaleString()}
        </div>
      </div>
    </div>
  );
}
