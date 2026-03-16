'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { BarChart3, TrendingUp, History, Brain } from 'lucide-react';

export function Sidebar() {
  const pathname = usePathname();

  const navItems = [
    {
      href: '/',
      label: 'Market Dashboard',
      icon: BarChart3,
      active: pathname === '/',
    },
    {
      href: '/prediction',
      label: 'Prediction',
      icon: TrendingUp,
      active: pathname === '/prediction',
    },
    {
      href: '/backtesting',
      label: 'Backtesting',
      icon: History,
      active: pathname === '/backtesting',
    },
    {
      href: '/analytics',
      label: 'Model Analytics',
      icon: Brain,
      active: pathname === '/analytics',
    },
  ];

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-700 h-screen flex flex-col">
      <div className="p-6 border-b border-slate-700">
        <h1 className="text-xl font-bold text-white">Stock Prediction</h1>
        <p className="text-xs text-slate-400 mt-1">ML Trading System</p>
      </div>

      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                item.active
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800'
              }`}
            >
              <Icon size={20} />
              <span className="font-medium">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-slate-700">
        <p className="text-xs text-slate-500">© 2026 Stock Prediction</p>
      </div>
    </aside>
  );
}
