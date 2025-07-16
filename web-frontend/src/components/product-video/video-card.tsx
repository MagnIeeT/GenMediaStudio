"use client";

import { Card, CardFooter, CardHeader } from "@/components/ui/card";
import { VideoJob } from "@/types/product-video";

interface VideoCardProps {
  job: VideoJob;
}

export function VideoCard({ job }: VideoCardProps) {
  return (
    <Card className="py-0 overflow-hidden gap-0">
      <CardHeader className="px-0 aspect-video">
        <video src={job.signed_url} controls className="w-full h-full" />
      </CardHeader>
      <CardFooter className="py-4 flex justify-between">
        <p className="text-xs text-muted-foreground">
          {new Date(job.created_at).toLocaleDateString()}
        </p>
        <p className="text-xs text-muted-foreground capitalize">{job.status}</p>
      </CardFooter>
    </Card>
  );
}
