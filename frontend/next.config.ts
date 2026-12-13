import type { NextConfig } from "next";
const config: NextConfig={output:"export",trailingSlash:true,devIndicators:false,experimental:{cpus:2},eslint:{ignoreDuringBuilds:true}};
export default config
