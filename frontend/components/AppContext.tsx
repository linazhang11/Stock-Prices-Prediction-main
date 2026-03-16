'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { fetchStocks } from '@/lib/api';

interface AppContextType {
  selectedStock: string;
  setSelectedStock: (stock: string) => void;
  stocks: string[];
  loading: boolean;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [selectedStock, setSelectedStock] = useState('AAPL');
  const [stocks, setStocks] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadStocks = async () => {
      try {
        const data = await fetchStocks();
        setStocks(data);
      } catch (error) {
        console.error('Failed to load stocks:', error);
        setStocks(['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']);
      } finally {
        setLoading(false);
      }
    };

    loadStocks();
  }, []);

  return (
    <AppContext.Provider value={{ selectedStock, setSelectedStock, stocks, loading }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within AppProvider');
  }
  return context;
}
