import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  output: 'standalone',
  watchOptions:
    process.env.NEXT_WATCH_POLLING === 'true'
      ? { pollIntervalMs: 1000 }
      : undefined,
};

export default nextConfig;
