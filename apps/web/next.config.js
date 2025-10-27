/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  typescript: {
    ignoreBuildErrors: false,
  },
  eslint: {
    ignoreDuringBuilds: false,
  },
  images: {
    domains: ['localhost'],
  },
  async rewrites() {
    return [
      {
        source: '/api/documents/:path*',
        destination: `${process.env.NEXT_PUBLIC_DOCUMENT_SERVICE_URL || 'http://localhost:8001'}/api/v1/:path*`,
      },
      {
        source: '/api/clauses/:path*',
        destination: `${process.env.NEXT_PUBLIC_CLAUSE_SERVICE_URL || 'http://localhost:8002'}/api/v1/:path*`,
      },
      {
        source: '/api/compliance/:path*',
        destination: `${process.env.NEXT_PUBLIC_COMPLIANCE_SERVICE_URL || 'http://localhost:8003'}/api/v1/:path*`,
      },
      {
        source: '/api/collaboration/:path*',
        destination: `${process.env.NEXT_PUBLIC_COLLABORATION_SERVICE_URL || 'http://localhost:8004'}/api/v1/:path*`,
      },
      {
        source: '/api/export/:path*',
        destination: `${process.env.NEXT_PUBLIC_EXPORT_SERVICE_URL || 'http://localhost:8005'}/api/v1/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;
