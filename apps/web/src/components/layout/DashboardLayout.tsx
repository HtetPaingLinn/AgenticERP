'use client';

import { ReactNode } from 'react';
import Sidebar from './Sidebar';
import TopBar from './TopBar';

interface DashboardLayoutProps {
  children: ReactNode;
  title?: string;
  subtitle?: string;
}

export default function DashboardLayout({ 
  children, 
  title = 'Dashboard',
  subtitle = 'Overview of your business metrics'
}: DashboardLayoutProps) {
  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      
      <div className="flex-1 flex flex-col overflow-hidden min-h-0">
        <TopBar title={title} subtitle={subtitle} />
        
        <main className="flex-1 overflow-auto p-6 flex flex-col">
          {children}
        </main>
      </div>
    </div>
  );
}
