import { MetricServiceClient } from "@google-cloud/monitoring";
import { NextRequest, NextResponse } from "next/server";

const METRIC_NAMES: { [key: string]: string } = {
  TTFB: "Time to First Byte",
  FCP: "First Contentful Paint",
  LCP: "Largest Contentful Paint",
  FID: "First Input Delay",
  CLS: "Cumulative Layout Shift",
  INP: "Interaction to Next Paint",
};

const client = new MetricServiceClient();

async function sendToCloudMonitoring(metric: {
  name: string;
  value: number;
  pathname: string;
}) {
  const projectId = await client.getProjectId();
  const timeSeries = [
    {
      metric: {
        type: `custom.googleapis.com/web-vitals/${metric.name.toLowerCase()}`,
        labels: {
          pathname: metric.pathname,
        },
      },
      resource: {
        type: "global",
        labels: {
          project_id: projectId,
        },
      },
      points: [
        {
          interval: {
            endTime: {
              seconds: Date.now() / 1000,
            },
          },
          value: {
            doubleValue: metric.value,
          },
        },
      ],
    },
  ];

  const request = {
    name: client.projectPath(projectId),
    timeSeries,
  };

  await client.createTimeSeries(request);
}

export async function POST(request: NextRequest) {
  const body = await request.json();
  const { pathname, metric } = body;

  if (process.env.NODE_ENV === "production") {
    await sendToCloudMonitoring({ ...metric, pathname });
  } else {
    const metricName = METRIC_NAMES[metric.name] || metric.name;
    console.log(
      `[Web Vitals] ${metricName} on ${pathname}: ${Math.round(metric.value)}ms`
    );
  }

  return NextResponse.json({ status: "ok" });
}
