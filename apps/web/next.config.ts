import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  eslint: {
    ignoreDuringBuilds: true,
  },
  // Allow runtime environment variables in API routes
  experimental: {
    // This is needed for Docker to pick up runtime env vars
  },
  env: {
    FASTAPI_URL: process.env.FASTAPI_URL || '',
  },
};

export default nextConfig;
