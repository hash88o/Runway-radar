'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { apiClient } from '@/lib/api';
import type { AnalyticsSummary, Transaction, PaginatedResponse } from '@/types';
import MetricCard from '@/components/MetricCard';
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  ShoppingCart,
  AlertCircle,
  RefreshCw,
  Upload as UploadIcon,
  BarChart3,
  ArrowRight,
  FileText,
  CheckCircle2,
  XCircle,
} from 'lucide-react';

export default function Dashboard() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [recentTransactions, setRecentTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const storeId = typeof window !== 'undefined' ? localStorage.getItem('store_id') || 'default' : 'default';

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }
      setError(null);

      const [summaryData, transactionsData] = await Promise.all([
        apiClient.getAnalyticsSummary(storeId).catch((err: any) => {
          console.error('Analytics summary error:', err);
          const errorMsg = err.response?.data?.detail || err.response?.data?.error || err.message || 'Failed to load analytics summary';
          throw new Error(errorMsg);
        }),
        apiClient.getTransactions({ store_id: storeId, page: 1, page_size: 10 }).catch((err: any) => {
          console.error('Transactions error:', err);
          return {
            transactions: [],
            pagination: {
              page: 1,
              page_size: 10,
              total: 0,
              total_pages: 0,
              has_next: false,
              has_prev: false,
            },
          } as PaginatedResponse<Transaction>;
        }),
      ]);

      setSummary(summaryData);
      setRecentTransactions((transactionsData as PaginatedResponse<Transaction>).transactions);
    } catch (err: any) {
      console.error('Dashboard load error:', err);
      const errorMessage = err.response?.data?.detail || err.response?.data?.error || err.message || 'Failed to load dashboard data';
      setError(errorMessage);
      setSummary({
        total_revenue: '0',
        total_cost: '0',
        total_profit: '0',
        total_transactions: 0,
        total_items_sold: '0',
        profit_margin: null,
        period_start: null,
        period_end: null,
      });
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const hasNoData = summary && parseFloat(summary.total_revenue) === 0 && summary.total_transactions === 0;

  if (loading) {
    return (
      <div className="container mx-auto p-8">
        <div className="flex items-center justify-center min-h-[60vh]">
          <div className="text-center">
            <RefreshCw className="h-12 w-12 text-blue-600 animate-spin mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-700">Loading dashboard data...</p>
            <p className="text-sm text-gray-500 mt-2">Please wait</p>
          </div>
        </div>
      </div>
    );
  }

  if (error && !summary) {
    return (
      <div className="container mx-auto p-8 max-w-4xl">
        <div className="bg-white rounded-xl shadow-lg p-8">
          <div className="flex items-start space-x-4">
            <div className="flex-shrink-0">
              <AlertCircle className="h-10 w-10 text-red-500" />
            </div>
            <div className="flex-1">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Error Loading Data</h2>
              <p className="text-gray-700 mb-4">{error}</p>
              {error.includes('Database connection') || error.includes('MongoDB') ? (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                  <p className="font-semibold text-red-800 mb-2">Troubleshooting Steps:</p>
                  <ul className="list-disc list-inside space-y-1 text-sm text-red-700">
                    <li>Check that the backend server is running on port 8000</li>
                    <li>Verify MongoDB connection settings in the backend</li>
                    <li>Check the backend logs for connection errors</li>
                    <li>Ensure the API is accessible at http://localhost:8000</li>
                  </ul>
                </div>
              ) : null}
              <button
                onClick={() => loadData(false)}
                className="inline-flex items-center space-x-2 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors duration-200 font-medium"
              >
                <RefreshCw className="h-5 w-5" />
                <span>Retry</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6 md:p-8 max-w-7xl">
      {/* Header */}
      <div className="mb-8 flex flex-col md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-2">Dashboard</h1>
          <p className="text-gray-600">Welcome to your store analytics overview</p>
        </div>
        <button
          onClick={() => loadData(true)}
          disabled={refreshing}
          className="mt-4 md:mt-0 inline-flex items-center space-x-2 bg-white border border-gray-300 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors duration-200 font-medium disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Error Banner */}
      {error && summary && (
        <div className="mb-6 bg-yellow-50 border-l-4 border-yellow-400 p-4 rounded-lg">
          <div className="flex items-start">
            <AlertCircle className="h-5 w-5 text-yellow-600 mt-0.5 mr-3" />
            <div>
              <p className="font-semibold text-yellow-800">Warning</p>
              <p className="text-sm text-yellow-700">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Empty State */}
      {hasNoData && !error && (
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl shadow-lg p-8 md:p-12 mb-8 border border-blue-100">
          <div className="text-center max-w-2xl mx-auto">
            <div className="inline-flex items-center justify-center w-20 h-20 bg-blue-100 rounded-full mb-6">
              <FileText className="h-10 w-10 text-blue-600" />
            </div>
            <h2 className="text-2xl md:text-3xl font-bold text-gray-900 mb-3">Get Started with Your Analytics</h2>
            <p className="text-gray-600 mb-8 text-lg">
              You haven't uploaded any transaction data yet. Upload your first file to see insights and analytics.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                href="/upload"
                className="inline-flex items-center justify-center space-x-2 bg-blue-600 text-white px-8 py-4 rounded-lg hover:bg-blue-700 transition-all duration-200 font-semibold shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
              >
                <UploadIcon className="h-5 w-5" />
                <span>Upload Transaction File</span>
              </Link>
              <Link
                href="/analytics"
                className="inline-flex items-center justify-center space-x-2 bg-white border-2 border-blue-600 text-blue-600 px-8 py-4 rounded-lg hover:bg-blue-50 transition-all duration-200 font-semibold"
              >
                <BarChart3 className="h-5 w-5" />
                <span>View Analytics</span>
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* Metrics Grid */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <MetricCard
            title="Total Revenue"
            value={`$${parseFloat(summary.total_revenue).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color="green"
            icon={DollarSign}
          />
          <MetricCard
            title="Total Cost"
            value={`$${parseFloat(summary.total_cost).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color="red"
            icon={TrendingDown}
          />
          <MetricCard
            title="Net Profit"
            value={`$${parseFloat(summary.total_profit).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color={parseFloat(summary.total_profit) >= 0 ? 'green' : 'red'}
            icon={parseFloat(summary.total_profit) >= 0 ? TrendingUp : TrendingDown}
          />
          <MetricCard
            title="Transactions"
            value={summary.total_transactions.toLocaleString()}
            color="blue"
            icon={ShoppingCart}
          />
        </div>
      )}

      {/* Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Recent Transactions */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-gray-900 flex items-center space-x-2">
              <FileText className="h-6 w-6 text-blue-600" />
              <span>Recent Transactions</span>
            </h2>
            {recentTransactions.length > 0 && (
              <Link
                href="/analytics"
                className="text-sm text-blue-600 hover:text-blue-700 font-medium flex items-center space-x-1"
              >
                <span>View All</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            )}
          </div>

          {recentTransactions.length === 0 ? (
            <div className="text-center py-12">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-gray-100 rounded-full mb-4">
                <FileText className="h-8 w-8 text-gray-400" />
              </div>
              <p className="text-gray-500 font-medium mb-2">No transactions found</p>
              <p className="text-sm text-gray-400 mb-6">Upload a file to see your transactions here</p>
              <Link
                href="/upload"
                className="inline-flex items-center space-x-2 text-blue-600 hover:text-blue-700 font-medium"
              >
                <UploadIcon className="h-4 w-4" />
                <span>Upload File</span>
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      Date
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      Item
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      Category
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-semibold text-gray-600 uppercase tracking-wider">
                      Revenue
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {recentTransactions.map((tx) => (
                    <tr key={tx.id} className="hover:bg-gray-50 transition-colors duration-150">
                      <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-700">
                        {new Date(tx.date).toLocaleDateString('en-US', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric',
                        })}
                      </td>
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{tx.item_name}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{tx.category || 'N/A'}</td>
                      <td className="px-4 py-3 whitespace-nowrap text-sm font-semibold text-green-600 text-right">
                        ${parseFloat(tx.revenue).toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center space-x-2">
            <BarChart3 className="h-6 w-6 text-blue-600" />
            <span>Quick Actions</span>
          </h2>
          <div className="space-y-4">
            <Link
              href="/upload"
              className="flex items-center space-x-4 p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg hover:from-blue-100 hover:to-indigo-100 transition-all duration-200 group border border-blue-100"
            >
              <div className="flex-shrink-0 w-12 h-12 bg-blue-600 rounded-lg flex items-center justify-center group-hover:bg-blue-700 transition-colors">
                <UploadIcon className="h-6 w-6 text-white" />
              </div>
              <div className="flex-1">
                <p className="font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
                  Upload Transaction File
                </p>
                <p className="text-sm text-gray-600">Add new transaction data</p>
              </div>
              <ArrowRight className="h-5 w-5 text-gray-400 group-hover:text-blue-600 transition-colors" />
            </Link>

            <Link
              href="/analytics"
              className="flex items-center space-x-4 p-4 bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg hover:from-green-100 hover:to-emerald-100 transition-all duration-200 group border border-green-100"
            >
              <div className="flex-shrink-0 w-12 h-12 bg-green-600 rounded-lg flex items-center justify-center group-hover:bg-green-700 transition-colors">
                <BarChart3 className="h-6 w-6 text-white" />
              </div>
              <div className="flex-1">
                <p className="font-semibold text-gray-900 group-hover:text-green-600 transition-colors">
                  View Analytics
                </p>
                <p className="text-sm text-gray-600">Explore detailed insights</p>
              </div>
              <ArrowRight className="h-5 w-5 text-gray-400 group-hover:text-green-600 transition-colors" />
            </Link>
          </div>

          {/* Status Indicator */}
          <div className="mt-8 pt-6 border-t border-gray-200">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-gray-600">System Status</span>
              {error ? (
                <span className="flex items-center space-x-1 text-sm text-red-600">
                  <XCircle className="h-4 w-4" />
                  <span>Error</span>
                </span>
              ) : (
                <span className="flex items-center space-x-1 text-sm text-green-600">
                  <CheckCircle2 className="h-4 w-4" />
                  <span>Active</span>
                </span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}