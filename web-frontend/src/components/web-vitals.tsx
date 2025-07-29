"use client";

import { usePathname } from "next/navigation";
import { useReportWebVitals } from "next/web-vitals";

export function WebVitals() {
  const pathname = usePathname();
  useReportWebVitals((metric) => {
    const url = "/api/web-vitals";
    const body = JSON.stringify({
      pathname,
      metric: { name: metric.name, value: metric.value },
    });

    if (navigator.sendBeacon) {
      navigator.sendBeacon(url, body);
    } else {
      fetch(url, { body, method: "POST", keepalive: true });
    }
  });

  return null;
}
