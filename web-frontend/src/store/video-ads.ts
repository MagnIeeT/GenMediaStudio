import { FormSchema } from "@/components/ads/video-ads-form";
import {
  AdVideoStatusResponse,
  FinalizeAdVideoResponse,
  Scene,
} from "@/types/video-ads";
import { create } from "zustand";

type VideoAdsState = {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  adId: string | null;
  setAdId: (adId: string | null) => void;
  finalVideo: FinalizeAdVideoResponse | null;
  setFinalVideo: (video: FinalizeAdVideoResponse | null) => void;
  formData: FormSchema;
  setFormData: (data: FormSchema) => void;
  model: string;
  setModel: (model: string) => void;
  scenes: Scene[];
  setScenes: (scenes: Scene[]) => void;
  statuses: AdVideoStatusResponse[];
  setStatuses: (statuses: AdVideoStatusResponse[]) => void;
};

export const useVideoAdsStore = create<VideoAdsState>((set) => ({
  activeTab: "generate",
  setActiveTab: (tab) => set({ activeTab: tab }),
  adId: null,
  setAdId: (adId) => set({ adId }),
  finalVideo: null,
  setFinalVideo: (video) => set({ finalVideo: video }),
  formData: {
    ad_description: "",
    number_of_scenes: 4,
    theme: "Cinematic",
  },
  setFormData: (data) => set({ formData: data }),
  model: "veo-2.0-generate-001",
  setModel: (model) => set({ model }),
  scenes: [],
  setScenes: (scenes) => set({ scenes }),
  statuses: [],
  setStatuses: (statuses) => set({ statuses }),
}));
