'use client';

import { useState } from 'react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import ChartCard from '@/components/dashboard/ChartCard';
import ProtectedRoute from '@/components/auth/ProtectedRoute';
import { PERMISSIONS } from '@/types/auth';

// Enhanced chart component with different visualization types
function AdvancedChart({ 
  data, 
  type = 'line',
  colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444'],
  labels = []
}: { 
  data: number[] | number[][];
  type?: 'line' | 'bar' | 'pie' | 'area';
  colors?: string[];
  labels?: string[];
}) {
  if (type === 'pie' && Array.isArray(data) && !Array.isArray(data[0])) {
    const total = (data as number[]).reduce((sum, val) => sum + val, 0);
    return (
      <div className="flex items-center justify-center h-64">
        <div className="relative w-48 h-48">
          <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
            {(data as number[]).map((value, index) => {
              const percentage = (value / total) * 100;
              const strokeDasharray = `${percentage} ${100 - percentage}`;
              const strokeDashoffset = -(data as number[]).slice(0, index).reduce((sum, val) => sum + (val / total) * 100, 0);
              
              return (
                <circle
                  key={index}
                  cx="50"
                  cy="50"
                  r="15.915"
                  fill="transparent"
                  stroke={colors[index % colors.length]}
                  strokeWidth="8"
                  strokeDasharray={strokeDasharray}
                  strokeDashoffset={strokeDashoffset}
                  className="transition-all duration-300"
                />
              );
            })}
          </svg>
        </div>
        <div className="ml-6 space-y-2">
          {(data as number[]).map((value, index) => (
            <div key={index} className="flex items-center">
              <div 
                className="w-3 h-3 rounded-full mr-2"
                style={{ backgroundColor: colors[index % colors.length] }}
              />
              <span className="text-sm text-gray-600">
                {labels[index] || `Series ${index + 1}`}: {value}
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  const flatData = Array.isArray(data[0]) ? (data as number[][]).flat() : (data as number[]);
  const max = Math.max(...flatData);
  
  return (
    <div className="h-64 flex items-end justify-between space-x-2">
      {Array.isArray(data[0]) ? 
        // Multi-series data
        (data as number[][]).map((series, seriesIndex) => (
          <div key={seriesIndex} className="flex-1 flex items-end justify-center space-x-1">
            {series.map((value, index) => (
              <div key={index} className="flex-1 flex flex-col items-center">
                <div 
                  className={`w-full rounded-t transition-all duration-300 hover:opacity-80`}
                  style={{ 
                    height: `${(value / max) * 100}%`,
                    backgroundColor: colors[index % colors.length]
                  }}
                />
              </div>
            ))}
          </div>
        )) :
        // Single series data
        (data as number[]).map((value, index) => (
          <div key={index} className="flex-1 flex flex-col items-center">
            <div 
              className={`w-full ${type === 'area' ? 'bg-gradient-to-t from-blue-500 to-blue-300' : 'bg-blue-500'} rounded-t transition-all duration-300 hover:opacity-80`}
              style={{ height: `${(value / max) * 100}%` }}
            />
            <span className="text-xs text-gray-500 mt-2">
              {labels[index] || new Date(Date.now() - ((data as number[]).length - index - 1) * 24 * 60 * 60 * 1000).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
            </span>
          </div>
        ))
      }
    </div>
  );
}

function AnalyticsContent() {
  const [dateRange, setDateRange] = useState('30d');
  
  // Mock analytics data
  const salesData = [12000, 15000, 18000, 14000, 22000, 25000, 28000];
  const customerGrowthData = [245, 267, 289, 312, 334, 356, 378];
  const revenueByCategory = [35000, 28000, 18000, 12000];
  const categoryLabels = ['Electronics', 'Accessories', 'Software', 'Services'];
  const conversionData = [2.4, 2.8, 3.1, 2.9, 3.5, 3.8, 4.2];
  
  const kpiData = [
    {
      title: 'Total Revenue',
      value: '$124,500',
      change: { value: 12.5, type: 'increase' as const },
      icon: '💰'
    },
    {
      title: 'Customer Acquisition',
      value: '156',
      change: { value: 8.2, type: 'increase' as const },
      icon: '👥'
    },
    {
      title: 'Conversion Rate',
      value: '4.2%',
      change: { value: 0.8, type: 'increase' as const },
      icon: '📈'
    },
    {
      title: 'Average Order Value',
      value: '$89.50',
      change: { value: 3.2, type: 'decrease' as const },
      icon: '🛒'
    }
  ];

  return (
    <DashboardLayout 
      title="Analytics & Reports" 
      subtitle="Comprehensive business intelligence and performance metrics"
    >
      {/* Date Range Selector */}
      <div className="flex justify-between items-center mb-6">
        <div className="flex space-x-2">
          {['7d', '30d', '90d', '1y'].map((range) => (
            <button
              key={range}
              onClick={() => setDateRange(range)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                dateRange === range
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {range === '7d' ? 'Last 7 days' :
               range === '30d' ? 'Last 30 days' :
               range === '90d' ? 'Last 90 days' : 'Last year'}
            </button>
          ))}
        </div>
        <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
          📊 Export Report
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {kpiData.map((kpi, index) => (
          <div key={index} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-center justify-between">
              <div className="flex-1">
                <p className="text-sm font-medium text-gray-600 mb-1">{kpi.title}</p>
                <p className="text-3xl font-bold text-gray-900">{kpi.value}</p>
                
                <div className="flex items-center mt-2">
                  <span className={`text-sm font-medium ${
                    kpi.change.type === 'increase' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {kpi.change.type === 'increase' ? '↗' : '↘'} {kpi.change.value}%
                  </span>
                  <span className="text-sm text-gray-500 ml-2">vs last period</span>
                </div>
              </div>
              
              <div className="w-12 h-12 rounded-lg bg-blue-50 flex items-center justify-center">
                <span className="text-2xl">{kpi.icon}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <ChartCard 
          title="Revenue Trend" 
          subtitle="Daily revenue over time"
          actions={
            <select className="text-sm border border-gray-300 rounded-md px-3 py-1">
              <option>Revenue</option>
              <option>Profit</option>
              <option>Orders</option>
            </select>
          }
        >
          <AdvancedChart data={salesData} type="area" />
        </ChartCard>

        <ChartCard 
          title="Customer Growth" 
          subtitle="New customers acquired"
        >
          <AdvancedChart data={customerGrowthData} type="line" colors={['#10B981']} />
        </ChartCard>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <ChartCard 
          title="Revenue by Category" 
          subtitle="Distribution of sales by product category"
        >
          <AdvancedChart 
            data={revenueByCategory} 
            type="pie" 
            labels={categoryLabels}
            colors={['#3B82F6', '#10B981', '#F59E0B', '#EF4444']}
          />
        </ChartCard>

        <ChartCard 
          title="Conversion Rate" 
          subtitle="Website visitor to customer conversion"
        >
          <AdvancedChart data={conversionData} type="bar" colors={['#8B5CF6']} />
        </ChartCard>
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Top Products */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Performing Products</h3>
          <div className="space-y-4">
            {[
              { name: 'Premium Widget', revenue: '$12,250', growth: '+15%', color: 'bg-green-500' },
              { name: 'Standard Kit', revenue: '$9,450', growth: '+8%', color: 'bg-blue-500' },
              { name: 'Deluxe Package', revenue: '$15,600', growth: '+22%', color: 'bg-purple-500' },
              { name: 'Basic Component', revenue: '$6,890', growth: '+5%', color: 'bg-yellow-500' }
            ].map((product, index) => (
              <div key={index} className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className={`w-3 h-3 rounded-full ${product.color} mr-3`}></div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{product.name}</p>
                    <p className="text-xs text-gray-500">{product.revenue}</p>
                  </div>
                </div>
                <span className="text-sm font-medium text-green-600">{product.growth}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Customer Segments */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Customer Segments</h3>
          <div className="space-y-4">
            {[
              { segment: 'Enterprise', count: 45, percentage: 35, color: 'bg-blue-500' },
              { segment: 'SMB', count: 89, percentage: 45, color: 'bg-green-500' },
              { segment: 'Startup', count: 67, percentage: 25, color: 'bg-purple-500' },
              { segment: 'Individual', count: 23, percentage: 15, color: 'bg-yellow-500' }
            ].map((segment, index) => (
              <div key={index} className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm font-medium text-gray-900">{segment.segment}</span>
                  <span className="text-sm text-gray-600">{segment.count} customers</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full ${segment.color}`}
                    style={{ width: `${segment.percentage}%` }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Geographic Distribution */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Sales by Region</h3>
          <div className="space-y-4">
            {[
              { region: 'North America', revenue: '$45,200', percentage: 42 },
              { region: 'Europe', revenue: '$32,100', percentage: 30 },
              { region: 'Asia Pacific', revenue: '$28,900', percentage: 27 },
              { region: 'Others', revenue: '$8,300', percentage: 8 }
            ].map((region, index) => (
              <div key={index} className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-900">{region.region}</p>
                  <p className="text-xs text-gray-500">{region.revenue}</p>
                </div>
                <div className="flex items-center">
                  <div className="w-16 bg-gray-200 rounded-full h-2 mr-2">
                    <div 
                      className="bg-blue-500 h-2 rounded-full"
                      style={{ width: `${region.percentage}%` }}
                    ></div>
                  </div>
                  <span className="text-sm text-gray-600 w-8">{region.percentage}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Reports */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Generated Reports</h3>
            <button className="text-sm text-blue-600 hover:text-blue-800">
              View All Reports
            </button>
          </div>
        </div>
        
        <div className="divide-y divide-gray-200">
          {[
            { name: 'Monthly Sales Report', type: 'Sales', date: '2024-01-15', size: '2.4 MB', status: 'completed' },
            { name: 'Customer Analysis Q4', type: 'Analytics', date: '2024-01-14', size: '1.8 MB', status: 'completed' },
            { name: 'Inventory Valuation', type: 'Inventory', date: '2024-01-13', size: '956 KB', status: 'processing' },
            { name: 'Financial Summary', type: 'Finance', date: '2024-01-12', size: '3.2 MB', status: 'completed' }
          ].map((report, index) => (
            <div key={index} className="px-6 py-4 hover:bg-gray-50">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="flex-shrink-0">
                    <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                      <span className="text-blue-600 text-lg">📊</span>
                    </div>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{report.name}</p>
                    <p className="text-sm text-gray-500">{report.type} • {report.date} • {report.size}</p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-3">
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    report.status === 'completed' ? 'bg-green-100 text-green-800' :
                    report.status === 'processing' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {report.status}
                  </span>
                  {report.status === 'completed' && (
                    <button className="text-blue-600 hover:text-blue-800 text-sm">
                      Download
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}

export default function Analytics() {
  return (
    <ProtectedRoute requiredPermission={PERMISSIONS.ANALYTICS_VIEW}>
      <AnalyticsContent />
    </ProtectedRoute>
  );
}
