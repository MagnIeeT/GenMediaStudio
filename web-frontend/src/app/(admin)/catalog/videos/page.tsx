import { listProductVideosAction } from "@/actions/product-video";
import { VideoCard } from "@/components/product-video/video-card";
import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Plus, Video } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Catalog Generation - Videos",
};

export default async function Page() {
  const videos = await listProductVideosAction();
  const hasVideos = videos && videos.jobs.length > 0;

  return (
    <>
      <TitleBar
        title="Catalog Generation - Videos"
        description="Create videos for your product catalog by providing a script and product details."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Made by You</h2>
        </div>
        {hasVideos ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {videos.jobs.map((job) => (
              <VideoCard key={job.id} job={job} />
            ))}
          </div>
        ) : (
          <div className="flex items-center justify-center h-full">
            <NonIdealState
              icon={<Video className="w-16 h-16 text-muted-foreground" />}
              title="No Videos Yet"
              description="You haven't generated any videos yet. Get started by creating a new one."
              action={{
                label: "Generate Video",
                href: "/catalog/videos/new",
              }}
            />
          </div>
        )}
      </div>
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Samples</h2>
        </div>
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Video className="w-16 h-16 text-muted-foreground" />}
            title="No Sample Video"
            description="No samples."
          />
        </div>
      </div>
      <Fab href="/catalog/videos/new" tooltip="New Video">
        <Plus />
      </Fab>
    </>
  );
}
