import type { NavItem, ProjectItem } from "@/types/sidebar";
import {
  Frame,
  Images,
  LayoutTemplate,
  Map,
  PartyPopper,
  PieChart,
  Shirt,
  Video,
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
      title: "Image Generation",
      url: "/image-gen",
      icon: Images,
    },
    {
      title: "Video Generation",
      url: "/video-gen",
      icon: Video,
    },
    {
      title: "Virtual Try-on",
      url: "/vton",
      icon: Shirt,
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
