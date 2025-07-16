"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AdVideoStatusResponse } from "@/types/video-ads";

interface SceneViewCardProps {
  status: AdVideoStatusResponse;
  index: number;
}

export function SceneViewCard({ status, index }: SceneViewCardProps) {
  const { video_job, music_job, narration_job } = status;

  return (
    <Card>
      <CardHeader className="gap-0">
        <CardTitle>Scene {index + 1}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-4 px-0">
        {video_job?.signed_url ? (
          <video src={video_job.signed_url} controls className="w-full" />
        ) : (
          <div className="flex items-center justify-center h-48 bg-muted rounded-md">
            <p className="text-muted-foreground">Generating video...</p>
          </div>
        )}
        <div className="flex flex-col gap-2 px-6">
          <div className="flex items-center gap-2">
            <h4 className="font-semibold">Video:</h4>
            <Badge>{video_job?.status}</Badge>
          </div>
          <div className="flex items-center gap-2">
            <h4 className="font-semibold">Music:</h4>
            <Badge>{music_job?.state}</Badge>
          </div>
          <div className="flex items-center gap-2">
            <h4 className="font-semibold">Narration:</h4>
            <Badge>{narration_job?.state}</Badge>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
