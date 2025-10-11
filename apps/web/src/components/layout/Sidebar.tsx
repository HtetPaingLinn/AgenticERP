'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';

interface SidebarItem {
  id: string;
  label: string;
  icon: string;
  href: string;
  badge?: string;
  children?: SidebarItem[];
}

const sidebarItems: SidebarItem[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    icon: '📊',
    href: '/dashboard',
  },
  {
    id: 'customers',
    label: 'Customers',
    icon: '👥',
    href: '/customers',
    badge: '24',
  },
  {
    id: 'inventory',
    label: 'Inventory',
    icon: '📦',
    href: '/inventory',
    children: [
      { id: 'products', label: 'Products', icon: '🏷️', href: '/inventory/products' },
      { id: 'categories', label: 'Categories', icon: '📂', href: '/inventory/categories' },
      { id: 'suppliers', label: 'Suppliers', icon: '🏭', href: '/inventory/suppliers' },
    ],
  },
  {
    id: 'sales',
    label: 'Sales',
    icon: '💰',
    href: '/sales',
    children: [
      { id: 'orders', label: 'Orders', icon: '📋', href: '/sales/orders' },
      { id: 'invoices', label: 'Invoices', icon: '🧾', href: '/sales/invoices', badge: '5' },
      { id: 'quotes', label: 'Quotes', icon: '💬', href: '/sales/quotes' },
    ],
  },
  {
    id: 'finance',
    label: 'Finance',
    icon: '💳',
    href: '/finance',
    children: [
      { id: 'accounts', label: 'Accounts', icon: '🏦', href: '/finance/accounts' },
      { id: 'transactions', label: 'Transactions', icon: '💸', href: '/finance/transactions' },
      { id: 'reports', label: 'Reports', icon: '📈', href: '/finance/reports' },
    ],
  },
  {
    id: 'hr',
    label: 'Human Resources',
    icon: '👤',
    href: '/hr',
    children: [
      { id: 'employees', label: 'Employees', icon: '👨‍💼', href: '/hr/employees' },
      { id: 'payroll', label: 'Payroll', icon: '💵', href: '/hr/payroll' },
      { id: 'attendance', label: 'Attendance', icon: '⏰', href: '/hr/attendance' },
    ],
  },
  {
    id: 'ai-assistant',
    label: 'AI Assistant',
    icon: '🤖',
    href: '/command-cockpit',
  },
  {
    id: 'data-agent',
    label: 'Data Agent',
    icon: '🕵️',
    href: '/data-agent',
  },
  {
    id: 'gmail',
    label: 'Gmail Agent',
    icon: '📧',
    href: '/gmail',
  },
  {
    id: 'analytics',
    label: 'Analytics',
    icon: '📈',
    href: '/analytics',
  },
  {
    id: 'settings',
    label: 'Settings',
    icon: '⚙️',
    href: '/settings',
  },
];

export default function Sidebar() {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [expandedItems, setExpandedItems] = useState<string[]>([]);
  const pathname = usePathname();
  const { user } = useAuth();

  const toggleExpanded = (itemId: string) => {
    setExpandedItems(prev => 
      prev.includes(itemId) 
        ? prev.filter(id => id !== itemId)
        : [...prev, itemId]
    );
  };

  const isActive = (href: string) => {
    return pathname === href || pathname.startsWith(href + '/');
  };

  const renderSidebarItem = (item: SidebarItem, level = 0) => {
    const hasChildren = item.children && item.children.length > 0;
    const isExpanded = expandedItems.includes(item.id);
    const active = isActive(item.href);

    return (
      <div key={item.id}>
        <div
          className={`flex items-center px-3 py-2 text-sm font-medium rounded-lg transition-colors ${
            active
              ? 'bg-blue-100 text-blue-900 border-r-2 border-blue-500'
              : 'text-gray-700 hover:bg-gray-100'
          } ${level > 0 ? 'ml-4' : ''}`}
        >
          {hasChildren ? (
            <button
              onClick={() => toggleExpanded(item.id)}
              className="flex items-center w-full text-left"
            >
              <span className="mr-3 text-lg">{item.icon}</span>
              {!isCollapsed && (
                <>
                  <span className="flex-1">{item.label}</span>
                  {item.badge && (
                    <span className="ml-2 px-2 py-0.5 text-xs bg-red-100 text-red-800 rounded-full">
                      {item.badge}
                    </span>
                  )}
                  <span className={`ml-2 transition-transform ${isExpanded ? 'rotate-90' : ''}`}>
                    ▶
                  </span>
                </>
              )}
            </button>
          ) : (
            <Link href={item.href} className="flex items-center w-full">
              <span className="mr-3 text-lg">{item.icon}</span>
              {!isCollapsed && (
                <>
                  <span className="flex-1">{item.label}</span>
                  {item.badge && (
                    <span className="ml-2 px-2 py-0.5 text-xs bg-red-100 text-red-800 rounded-full">
                      {item.badge}
                    </span>
                  )}
                </>
              )}
            </Link>
          )}
        </div>
        
        {hasChildren && isExpanded && !isCollapsed && (
          <div className="mt-1 space-y-1">
            {item.children!.map(child => renderSidebarItem(child, level + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className={`bg-white border-r border-gray-200 transition-all duration-300 ${
      isCollapsed ? 'w-16' : 'w-64'
    }`}>
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200">
        {!isCollapsed && (
          <div>
            <h1 className="text-xl font-bold text-gray-900">🤖 Agentic ERP</h1>
            <p className="text-xs text-gray-500">AI-Powered Business</p>
          </div>
        )}
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="p-1 rounded-md hover:bg-gray-100"
        >
          <span className="text-lg">{isCollapsed ? '▶' : '◀'}</span>
        </button>
      </div>

      {/* User Info */}
      {!isCollapsed && user && (
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white text-sm font-medium">
              {user.full_name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">
                {user.full_name}
              </p>
              <p className="text-xs text-gray-500 truncate">
                {user.role} • {user.email}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <nav className="p-4 space-y-2 flex-1 overflow-y-auto">
        {sidebarItems.map(item => renderSidebarItem(item))}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200">
        {!isCollapsed && (
          <div className="text-xs text-gray-500 text-center">
            <p>Version 1.0.0</p>
            <p className="mt-1">© 2024 Agentic ERP</p>
          </div>
        )}
      </div>
    </div>
  );
}
