import type { NavItem, ProjectItem, UserProfile } from "@/types/sidebar";
import {
  Bot,
  Frame,
  LayoutTemplate,
  Map,
  PartyPopper,
  PieChart,
  Settings2,
} from "lucide-react";

export const SIDEBAR_CONFIG: {
  navMain: NavItem[];
  projects: ProjectItem[];
  user: UserProfile;
} = {
  user: {
    name: "Hannah Nichols",
    email: "hannah.nichols@example.com",
    avatar: "https://randomuser.me/api/portraits/thumb/women/75.jpg",
  },
  navMain: [
    {
      title: "Brand Kit",
      url: "/brand-kit",
      icon: Frame,
      items: [
        {
          title: "Color Palette",
          url: "/color-palette",
        },
        {
          title: "Logo Set",
          url: "/logo-set",
        },
        {
          title: "Fonts & Styling",
          url: "/fonts-styling",
        },
      ],
    },
    {
      title: "Templates",
      url: "/templates",
      icon: LayoutTemplate,
      items: [
        {
          title: "Create",
          url: "/create",
        },
        {
          title: "Library",
          url: "/library",
        },
      ],
    },
    {
      title: "Image Generation",
      url: "/image-generation",
      icon: Bot,
      items: [
        {
          title: "Product Shots",
          url: "/product-shots",
        },
      ],
    },
    {
      title: "Settings",
      url: "/settings",
      icon: Settings2,
      items: [
        {
          title: "General",
          url: "/general",
        },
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
