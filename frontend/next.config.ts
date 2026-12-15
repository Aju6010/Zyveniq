import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  experimental: {
    agentUpgrade: "security",
  },
  // The in-app browser may open the dev server through either loopback host.
  // Permit both so Next.js client resources and HMR work on localhost and 127.0.0.1.
  allowedDevOrigins: ["localhost", "127.0.0.1"],
};

export default nextConfig;
