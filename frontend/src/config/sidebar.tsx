import type { NavItem, ProjectItem } from "@/types/sidebar";
import {
  Box,
  Frame,
  Images,
  LayoutTemplate,
  Map,
  Megaphone,
  PartyPopper,
  PieChart,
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
      title: "Assets",
      url: "/assets",
      icon: Box,
      items: [
        { title: "Models", url: "/models" },
        { title: "Products", url: "/products" },
      ],
    },
    {
      title: "Catalog",
      url: "/catalog",
      icon: Images,
      items: [
        { title: "Virtual Try-on", url: "/vton" },
        {
          title: "Photoshoot",
          url: "/photoshoot",
          items: [
            { title: "New Model", url: "/new-model" },
            { title: "New Product", url: "/new" },
          ],
        },
        { title: "Contextualization", url: "/ctx" },
        { title: "Videos", url: "/videos" },
      ],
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
