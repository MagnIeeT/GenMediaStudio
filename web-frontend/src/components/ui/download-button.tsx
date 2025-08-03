"use client";

import { Button } from "@/components/ui/button";
import { Download } from "lucide-react";

export function DownloadButton({
  imageUrl,
  imageName,
}: {
  imageUrl: string;
  imageName: string;
}) {
  function handleDownload() {
    const link = document.createElement("a");
    link.href = imageUrl;
    link.download = imageName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  return (
    <Button size="icon" onClick={handleDownload}>
      <Download />
    </Button>
  );
}
