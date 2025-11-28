'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { apiClient } from '@/lib/api';
import type { AnalyticsSummary, TopItem, CategoryBreakdown, ProfitLossData, Insight } from '@/types';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [topItems, setTopItems] = useState<TopItem[]>([]);
  const [categories, setCategories] = useState<CategoryBreakdown[]>([]);
  const [profitLoss, setProfitLoss] = useState<ProfitLossData[]>([]);
  const [insights, setInsights] = useState<Insight[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');

  const storeId = typeof window !== 'undefined' ? localStorage.getItem('store_id') || 'default' : 'default';

  useEffect(() => {
    loadAnalytics();
  }, [startDate, endDate]);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      setError(null);

      const [summaryData, topItemsData, categoriesData, plData, insightsData] = await Promise.all([
        apiClient.getAnalyticsSummary(storeId, startDate || undefined, endDate || undefined),
        apiClient.getTopItems(storeId, {
          limit: 10,
          start_date: startDate || undefined,
          end_date: endDate || undefined,
        }),
        apiClient.getCategoryBreakdown(storeId, startDate || undefined, endDate || undefined),
        apiClient.getProfitLoss(storeId, {
          start_date: startDate || undefined,
          end_date: endDate || undefined,
          group_by: 'day',
        }),
        apiClient.getInsights(storeId, startDate || undefined, endDate || undefined),
      ]);

      setSummary(summaryData);
      setTopItems(topItemsData);
      setCategories(categoriesData);
      setProfitLoss(plData);
      setInsights(insightsData);
    } catch (err: any) {
      setError(err.message || 'Failed to load analytics data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto p-8">
        <div className="text-center">Loading analytics...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto p-8">
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          Error: {error}
        </div>
      </div>
    );
  }

  const plChartData = profitLoss.map((pl) => ({
    period: pl.period,
    revenue: parseFloat(pl.revenue),
    cost: parseFloat(pl.cost),
    profit: parseFloat(pl.profit),
  }));

  const categoryChartData = categories.map((cat) => ({
    name: cat.category,
    value: parseFloat(cat.total_revenue),
  }));

  const topItemsChartData = topItems.map((item) => ({
    name: item.item_name.length > 20 ? item.item_name.substring(0, 20) + '...' : item.item_name,
    revenue: parseFloat(item.total_revenue),
    profit: parseFloat(item.total_profit),
  }));

  return (
    <div className="container mx-auto p-6 md:p-8 max-w-7xl">
      <div className="mb-8">
        <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-2">Analytics Dashboard</h1>
        <p className="text-gray-600 text-lg">Detailed insights into your business performance</p>
      </div>

      <div className="mb-6 bg-white rounded-xl shadow-lg p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Start Date</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">End Date</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>
      </div>

      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <MetricCard
            title="Total Revenue"
            value={`$${parseFloat(summary.total_revenue).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color="green"
          />
          <MetricCard
            title="Total Cost"
            value={`$${parseFloat(summary.total_cost).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color="red"
          />
          <MetricCard
            title="Net Profit"
            value={`$${parseFloat(summary.total_profit).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
            color={parseFloat(summary.total_profit) >= 0 ? 'green' : 'red'}
          />
          <MetricCard
            title="Profit Margin"
            value={
              summary.profit_margin
                ? `${parseFloat(summary.profit_margin).toFixed(2)}%`
                : 'N/A'
            }
            color="blue"
          />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h2 className="text-xl font-bold mb-4">Profit & Loss Over Time</h2>
          {profitLoss.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No data available for selected period</p>
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={plChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis />
                <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
                <Legend />
                <Line type="monotone" dataKey="revenue" stroke="#00C49F" name="Revenue" />
                <Line type="monotone" dataKey="cost" stroke="#FF8042" name="Cost" />
                <Line type="monotone" dataKey="profit" stroke="#0088FE" name="Profit" />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <h2 className="text-xl font-bold mb-4">Category Breakdown</h2>
          {categories.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No category data available</p>
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={categoryChartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {categoryChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-xl font-bold mb-4">Top Selling Items</h2>
        {topItems.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No items data available</p>
        ) : (
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={topItemsChartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
              <YAxis />
              <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
              <Legend />
              <Bar dataKey="revenue" fill="#00C49F" name="Revenue" />
              <Bar dataKey="profit" fill="#0088FE" name="Profit" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold mb-4">Top Items Table</h2>
        {topItems.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No items data available</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Item</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Category</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Revenue</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Profit</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Margin</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {topItems.map((item, idx) => (
                  <tr key={idx}>
                    <td className="px-4 py-3 text-sm">{item.item_name}</td>
                    <td className="px-4 py-3 text-sm">{item.category}</td>
                    <td className="px-4 py-3 text-sm">${parseFloat(item.total_revenue).toFixed(2)}</td>
                    <td className="px-4 py-3 text-sm">${parseFloat(item.total_profit).toFixed(2)}</td>
                    <td className="px-4 py-3 text-sm">
                      {item.profit_margin
                        ? `${parseFloat(item.profit_margin).toFixed(2)}%`
                        : 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
                                                                                    
      {insights.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-xl font-bold mb-4">Business Insights</h2>
          <div className="space-y-4">
            {insights.map((insight, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-lg border-l-4 ${
                  insight.type === 'warning'
                    ? 'bg-yellow-50 border-yellow-400'
                    : insight.type === 'error'
                    ? 'bg-red-50 border-red-400'
                    : insight.type === 'success'
                    ? 'bg-green-50 border-green-400'
                    : 'bg-blue-50 border-blue-400'
                }`}
              >
                <h3 className="font-semibold mb-1">{insight.title}</h3>
                <p className="text-sm">{insight.message}</p>
                <span className="text-xs text-gray-500 mt-2 inline-block">
                  Priority: {insight.priority}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function MetricCard({ title, value, color }: { title: string; value: string; color: string }) {
  const colorClasses: Record<string, string> = {
    green: 'border-green-500 text-green-700',
    red: 'border-red-500 text-red-700',
    blue: 'border-blue-500 text-blue-700',
  };

  return (
    <div className={`bg-white rounded-lg shadow p-6 border-l-4 ${colorClasses[color] || colorClasses.blue}`}>
      <h3 className="text-sm font-medium text-gray-600 mb-2">{title}</h3>
      <p className="text-2xl font-bold">{value}</p>
    </div>
  );
}
