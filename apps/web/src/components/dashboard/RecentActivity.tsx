'use client';

interface Activity {
  id: string;
  type: 'order' | 'payment' | 'inventory' | 'customer';
  title: string;
  description: string;
  timestamp: string;
  amount?: string;
  status?: 'success' | 'pending' | 'warning' | 'error';
}

const mockActivities: Activity[] = [
  {
    id: '1',
    type: 'order',
    title: 'New Order #1234',
    description: 'Order placed by John Smith',
    timestamp: '2 minutes ago',
    amount: '$1,250.00',
    status: 'success'
  },
  {
    id: '2',
    type: 'payment',
    title: 'Payment Received',
    description: 'Invoice #INV-2024-001 paid',
    timestamp: '15 minutes ago',
    amount: '$3,500.00',
    status: 'success'
  },
  {
    id: '3',
    type: 'inventory',
    title: 'Low Stock Alert',
    description: 'Product "Widget A" running low',
    timestamp: '1 hour ago',
    status: 'warning'
  },
  {
    id: '4',
    type: 'customer',
    title: 'New Customer',
    description: 'Sarah Johnson registered',
    timestamp: '2 hours ago',
    status: 'success'
  },
  {
    id: '5',
    type: 'order',
    title: 'Order Shipped',
    description: 'Order #1230 shipped to customer',
    timestamp: '3 hours ago',
    status: 'success'
  }
];

export default function RecentActivity() {
  const getActivityIcon = (type: Activity['type']) => {
    switch (type) {
      case 'order': return '📦';
      case 'payment': return '💰';
      case 'inventory': return '📊';
      case 'customer': return '👤';
      default: return '📋';
    }
  };

  const getStatusColor = (status?: Activity['status']) => {
    switch (status) {
      case 'success': return 'bg-green-100 text-green-800';
      case 'warning': return 'bg-yellow-100 text-yellow-800';
      case 'error': return 'bg-red-100 text-red-800';
      case 'pending': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Recent Activity</h3>
          <button className="text-sm text-blue-600 hover:text-blue-800">
            View All
          </button>
        </div>
      </div>
      
      <div className="divide-y divide-gray-200">
        {mockActivities.map((activity) => (
          <div key={activity.id} className="p-6 hover:bg-gray-50">
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0">
                <div className="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center">
                  <span className="text-lg">{getActivityIcon(activity.type)}</span>
                </div>
              </div>
              
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {activity.title}
                  </p>
                  {activity.amount && (
                    <p className="text-sm font-semibold text-gray-900">
                      {activity.amount}
                    </p>
                  )}
                </div>
                
                <p className="text-sm text-gray-600 mt-1">
                  {activity.description}
                </p>
                
                <div className="flex items-center justify-between mt-2">
                  <p className="text-xs text-gray-500">
                    {activity.timestamp}
                  </p>
                  {activity.status && (
                    <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(activity.status)}`}>
                      {activity.status}
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
