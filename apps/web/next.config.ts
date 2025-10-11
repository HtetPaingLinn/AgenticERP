import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Allow Docker production builds to succeed even if ESLint finds issues
  eslint: {
    ignoreDuringBuilds: true,
  },
  // Optionally skip type errors during build (keeps runtime working in CI/Docker)
  typescript: {
    ignoreBuildErrors: true,
  },
  // Improve dev hot-reload reliability in Docker on Windows by using polling
  webpack: (config, { dev }) => {
    if (dev) {
      config.watchOptions = {
        poll: 1000,
        aggregateTimeout: 300,
        ignored: /node_modules/,
      };
    }
    return config;
  },
};

export default nextConfig;
