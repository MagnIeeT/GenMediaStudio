import { NextRequest, NextResponse } from "next/server";

const METRIC_NAMES: { [key: string]: string } = {
  TTFB: "Time to First Byte",
  FCP: "First Contentful Paint",
  LCP: "Largest Contentful Paint",
  FID: "First Input Delay",
  CLS: "Cumulative Layout Shift",
  INP: "Interaction to Next Paint",
};

export async function POST(request: NextRequest) {
  const body = await request.json();
  const { pathname, metric } = body;
  const metricName = METRIC_NAMES[metric.name] || metric.name;
  console.log(
    `[Web Vitals] ${metricName} on ${pathname}: ${Math.round(metric.value)}ms`
  );
  return NextResponse.json({ status: "ok" });
}
