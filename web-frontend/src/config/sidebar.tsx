import type { NavItem, ProjectItem } from "@/types/sidebar";
import {
  Frame,
  Images,
  LayoutTemplate,
  Map,
  Megaphone,
  PartyPopper,
  PieChart,
  VenetianMask,
} from "lucide-react";

export const SIDEBAR_CONFIG: {
  navMain: NavItem[];
  projects: ProjectItem[];
} = {
  navMain: [
    {
      title: "Brand Kit",
      url: "/brand-kit",
      icon: Frame,
    },
    {
      title: "Templates",
      url: "/templates",
      icon: LayoutTemplate,
    },
    {
      title: "Models",
      url: "/models",
      icon: VenetianMask,
    },
    {
      title: "Advertising",
      url: "/ads",
      icon: Megaphone,
      items: [
        { title: "Image Ads", url: "/image-ads" },
        { title: "Video Ads", url: "/video-ads" },
      ],
    },
    {
      title: "Catalog",
      url: "/catalog",
      icon: Images,
      items: [
        { title: "Virtual Try-on", url: "/vton" },
        { title: "Photoshoot", url: "/photoshoot" },
        { title: "Contextualization", url: "/ctx" },
        { title: "Videos", url: "/videos" },
      ],
    },
  ],
  projects: [
    {
      name: "New Year Campaign",
      url: "#",
      icon: PartyPopper,
    },
    {
      name: "Sales & Marketing",
      url: "#",
      icon: PieChart,
    },
    {
      name: "Travel",
      url: "#",
      icon: Map,
    },
  ],
};
