'use client';

import DashboardLayout from '@/components/layout/DashboardLayout';
import MetricCard from '@/components/dashboard/MetricCard';
import ChartCard from '@/components/dashboard/ChartCard';
import RecentActivity from '@/components/dashboard/RecentActivity';
import ProtectedRoute from '@/components/auth/ProtectedRoute';
import { PERMISSIONS } from '@/types/auth';

// Mock chart component - in real app, use recharts or similar
function SimpleChart({ data, type = 'line' }: { data: number[], type?: 'line' | 'bar' }) {
  const max = Math.max(...data);
  
  return (
    <div className="h-64 flex items-end justify-between space-x-2">
      {data.map((value, index) => (
        <div key={index} className="flex-1 flex flex-col items-center">
          <div 
            className={`w-full ${type === 'bar' ? 'bg-blue-500' : 'bg-gradient-to-t from-blue-500 to-blue-300'} rounded-t`}
            style={{ height: `${(value / max) * 100}%` }}
          />
          <span className="text-xs text-gray-500 mt-2">
            {new Date(Date.now() - (data.length - index - 1) * 24 * 60 * 60 * 1000).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
          </span>
        </div>
      ))}
    </div>
  );
}

function DashboardContent() {
  // Mock data - in real app, fetch from API
  const revenueData = [12000, 15000, 18000, 14000, 22000, 25000, 28000];
  const ordersData = [45, 52, 48, 61, 55, 67, 73];
  const inventoryData = [85, 82, 78, 75, 73, 70, 68];

  return (
    <DashboardLayout 
      title="Dashboard" 
      subtitle="Welcome back! Here's what's happening with your business today."
    >
      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <MetricCard
          title="Total Revenue"
          value="$124,500"
          change={{ value: 12.5, type: 'increase', period: 'last month' }}
          icon="💰"
          color="green"
        />
        <MetricCard
          title="New Orders"
          value="156"
          change={{ value: 8.2, type: 'increase', period: 'last week' }}
          icon="📦"
          color="blue"
        />
        <MetricCard
          title="Active Customers"
          value="2,847"
          change={{ value: 3.1, type: 'increase', period: 'last month' }}
          icon="👥"
          color="purple"
        />
        <MetricCard
          title="Pending Invoices"
          value="23"
          change={{ value: 15.3, type: 'decrease', period: 'last week' }}
          icon="🧾"
          color="yellow"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <ChartCard 
          title="Revenue Trend" 
          subtitle="Last 7 days"
          actions={
            <select className="text-sm border border-gray-300 rounded-md px-3 py-1">
              <option>Last 7 days</option>
              <option>Last 30 days</option>
              <option>Last 90 days</option>
            </select>
          }
        >
          <SimpleChart data={revenueData} type="line" />
        </ChartCard>

        <ChartCard 
          title="Order Volume" 
          subtitle="Daily orders"
          actions={
            <button className="text-sm text-blue-600 hover:text-blue-800">
              View Details
            </button>
          }
        >
          <SimpleChart data={ordersData} type="bar" />
        </ChartCard>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Activity */}
        <div className="lg:col-span-2">
          <RecentActivity />
        </div>

        {/* Quick Stats */}
        <div className="space-y-6">
          {/* Top Products */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Products</h3>
            <div className="space-y-4">
              {[
                { name: 'Premium Widget', sales: 245, revenue: '$12,250' },
                { name: 'Standard Kit', sales: 189, revenue: '$9,450' },
                { name: 'Deluxe Package', sales: 156, revenue: '$15,600' },
              ].map((product, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">{product.name}</p>
                    <p className="text-xs text-gray-500">{product.sales} units sold</p>
                  </div>
                  <p className="text-sm font-semibold text-gray-900">{product.revenue}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Inventory Status */}
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Inventory Status</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">In Stock</span>
                <span className="text-sm font-medium text-green-600">1,247 items</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Low Stock</span>
                <span className="text-sm font-medium text-yellow-600">23 items</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Out of Stock</span>
                <span className="text-sm font-medium text-red-600">5 items</span>
              </div>
            </div>
            <div className="mt-4">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div className="bg-green-500 h-2 rounded-full" style={{ width: '85%' }}></div>
              </div>
              <p className="text-xs text-gray-500 mt-1">85% inventory health</p>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

export default function Dashboard() {
  return (
    <ProtectedRoute requiredPermission={PERMISSIONS.DASHBOARD_VIEW}>
      <DashboardContent />
    </ProtectedRoute>
  );
}
