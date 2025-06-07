import {
  Bot,
  Frame,
  LayoutTemplate,
  Map,
  PartyPopper,
  PieChart,
  Settings2,
} from "lucide-react";

export const SIDEBAR_CONFIG = {
  user: {
    name: "Hannah Nichols",
    email: "hannah.nichols@example.com",
    avatar: "https://randomuser.me/api/portraits/thumb/women/75.jpg",
  },
  navMain: [
    {
      title: "Brand Kit",
      url: "#",
      icon: Frame,
      items: [
        {
          title: "Color Palette",
          url: "#",
        },
        {
          title: "Logo Set",
          url: "#",
        },
        {
          title: "Fonts & Styling",
          url: "#",
        },
      ],
    },
    {
      title: "Templates",
      url: "#",
      icon: LayoutTemplate,
      items: [
        {
          title: "Create",
          url: "#",
        },
        {
          title: "Library",
          url: "#",
        },
      ],
    },
    {
      title: "Image Generation",
      url: "#",
      icon: Bot,
      items: [
        {
          title: "Product Shots",
          url: "#",
        },
      ],
    },
    {
      title: "Settings",
      url: "#",
      icon: Settings2,
      items: [
        {
          title: "General",
          url: "#",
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
