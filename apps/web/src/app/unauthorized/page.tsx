'use client';

import Link from 'next/link';
import { useAuth } from '@/contexts/AuthContext';

export default function UnauthorizedPage() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <div className="text-center">
          <div className="text-6xl mb-4">🚫</div>
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Access Denied
          </h1>
          <p className="text-lg text-gray-600 mb-8">
            You don't have permission to access this resource.
          </p>
          
          {user && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-8">
              <div className="text-sm text-yellow-800">
                <p><strong>Current User:</strong> {user.full_name}</p>
                <p><strong>Role:</strong> {user.role}</p>
                <p><strong>Username:</strong> {user.username}</p>
              </div>
            </div>
          )}

          <div className="space-y-4">
            <div>
              <Link
                href="/command-cockpit"
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Go to Command Cockpit
              </Link>
            </div>
            
            <div>
              <Link
                href="/"
                className="inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Go to Home
              </Link>
            </div>

            <div>
              <button
                onClick={() => logout()}
                className="inline-flex items-center px-4 py-2 border border-red-300 text-sm font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
              >
                Logout & Login as Different User
              </button>
            </div>
          </div>

          <div className="mt-8 text-sm text-gray-500">
            <p>If you believe this is an error, please contact your administrator.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
