import { create } from "zustand";

type ImageAdsState = {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  template: string | null;
  setTemplate: (template: string | null) => void;
};

export const useImageAdsStore = create<ImageAdsState>((set) => ({
  activeTab: "select-template",
  setActiveTab: (tab) => set({ activeTab: tab }),
  template: null,
  setTemplate: (template) => set({ template }),
}));
