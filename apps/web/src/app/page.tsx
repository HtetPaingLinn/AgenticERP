'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";

export default function Home() {
  const { user, isAuthenticated, logout } = useAuth();
  const router = useRouter();

  useEffect(() => {
    // Redirect authenticated users to dashboard
    if (isAuthenticated && user) {
      router.push('/dashboard');
    }
  }, [isAuthenticated, user, router]);

  return (
    <div className="font-sans grid grid-rows-[20px_1fr_20px] items-center justify-items-center min-h-screen p-8 pb-20 gap-16 sm:p-20">
      <main className="flex flex-col gap-[32px] row-start-2 items-center sm:items-start">
        <div className="text-center sm:text-left">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            🤖 Agentic ERP
          </h1>
          <p className="text-lg text-gray-600 mb-8">
            AI-powered ERP system with RAG pipeline
          </p>
        </div>

        <div className="bg-white border border-gray-200 rounded-lg p-6 w-full max-w-md">
          {isAuthenticated && user ? (
            <div>
              <h2 className="text-xl font-semibold mb-4">👋 Welcome back!</h2>
              <div className="space-y-3">
                <div className="bg-green-50 border border-green-200 rounded-lg p-3">
                  <p className="text-sm text-green-800">
                    <strong>{user.full_name}</strong>
                  </p>
                  <p className="text-xs text-green-600">
                    Role: {user.role} • {user.email}
                  </p>
                </div>
                <div className="flex space-x-2">
                  <Link
                    href="/dashboard"
                    className="flex-1 text-center px-3 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 text-sm"
                  >
                    Open Dashboard
                  </Link>
                  <button
                    onClick={logout}
                    className="px-3 py-2 border border-gray-300 text-gray-700 rounded-md hover:bg-gray-50 text-sm"
                  >
                    Logout
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div>
              <h2 className="text-xl font-semibold mb-4">🚀 Get Started</h2>
              <ol className="space-y-3 text-sm mb-4">
                <li className="flex items-start">
                  <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded mr-3 mt-0.5">1</span>
                  <span>Start FastAPI server: <code className="bg-gray-100 px-1 rounded text-xs">python server.py</code></span>
                </li>
                <li className="flex items-start">
                  <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded mr-3 mt-0.5">2</span>
                  <span>Login to access ERP features</span>
                </li>
                <li className="flex items-start">
                  <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-1 rounded mr-3 mt-0.5">3</span>
                  <span>Explore the dashboard and modules</span>
                </li>
              </ol>
              <Link
                href="/login"
                className="block w-full text-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                Login to Continue
              </Link>
            </div>
          )}
        </div>

        <div className="flex gap-4 items-center flex-col sm:flex-row">
          <Link
            href="/dashboard"
            className="rounded-full border border-solid border-transparent transition-colors flex items-center justify-center bg-blue-600 text-white gap-2 hover:bg-blue-700 font-medium text-sm sm:text-base h-10 sm:h-12 px-4 sm:px-5 sm:w-auto"
          >
            📊 Dashboard
          </Link>
          <Link
            href="/command-cockpit"
            className="rounded-full border border-solid border-gray-300 transition-colors flex items-center justify-center hover:bg-gray-50 font-medium text-sm sm:text-base h-10 sm:h-12 px-4 sm:px-5 w-full sm:w-auto"
          >
            🚀 AI Assistant
          </Link>
        </div>
      </main>
      <footer className="row-start-3 flex gap-[24px] flex-wrap items-center justify-center">
        <div className="text-center text-sm text-gray-500">
          <p>🤖 Agentic ERP - AI-powered business management</p>
          <p className="mt-1">Next.js + FastAPI + RAG Pipeline</p>
        </div>
      </footer>
    </div>
  );
}
