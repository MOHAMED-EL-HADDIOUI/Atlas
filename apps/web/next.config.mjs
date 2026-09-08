/** @type {import('next').NextConfig} */
const API_INTERNAL = process.env.API_INTERNAL_URL || "http://atlas-api:8080";
const nextConfig = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${API_INTERNAL}/:path*` }];
  },
};
export default nextConfig;
