"use client";

import { finalizeAdVideoAction, getAdStatusAction } from "@/actions/video-ads";
import { SceneViewCard } from "@/components/ads/scene-view-card";
import { Button } from "@/components/ui/button";
import { useVideoAdsStore } from "@/store/video-ads";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

export function ViewGeneratedVideosTab() {
  const { adId, statuses, setStatuses } = useVideoAdsStore();
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const allCompleted = useMemo(() => {
    return statuses.every(
      (s) =>
        s.video_job?.status === "completed" || s.video_job?.status === "failed"
    );
  }, [statuses]);

  useEffect(() => {
    if (!adId) return;
    if (allCompleted) return;

    const fetchStatus = async () => {
      try {
        const res = await getAdStatusAction(adId);
        setStatuses(res);
      } catch (error) {
        console.error(error);
      }
    };

    const interval = setInterval(fetchStatus, 5000);
    fetchStatus();

    return () => clearInterval(interval);
  }, [adId, setStatuses, allCompleted]);

  async function handleFinalize() {
    if (!adId) return;
    setLoading(true);
    try {
      const video_gcs_uris = statuses
        .map((s) => s.video_job?.output_uri)
        .filter(Boolean) as string[];
      await finalizeAdVideoAction(video_gcs_uris);
      router.push("/ads/video-ads");
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-8">
      <div className="flex justify-end">
        <Button
          onClick={handleFinalize}
          disabled={
            loading ||
            !statuses.every((s) => s.video_job?.status === "completed")
          }
        >
          {loading ? "Finalizing..." : "Finalize Video"}
        </Button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {statuses.map((status, idx) => (
          <SceneViewCard key={status.scene_id} status={status} index={idx} />
        ))}
      </div>
    </div>
  );
}
