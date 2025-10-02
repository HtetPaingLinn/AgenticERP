'use client';

import { ReactNode } from 'react';
import Sidebar from './Sidebar';
import SimpleTopBar from './SimpleTopBar';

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
      
      <div className="flex-1 flex flex-col overflow-hidden">
        <SimpleTopBar title={title} subtitle={subtitle} />
        
        <main className="flex-1 overflow-hidden p-6 flex flex-col">
          {children}
        </main>
      </div>
    </div>
  );
}
