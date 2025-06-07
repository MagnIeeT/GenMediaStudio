import type { LucideIcon } from "lucide-react";

export type NavItem = {
  title: string;
  url: string;
  icon?: LucideIcon;
  items?: {
    title: string;
    url: string;
  }[];
};

export type ProjectItem = {
  name: string;
  url: string;
  icon: LucideIcon;
};

export type UserProfile = {
  name: string;
  email: string;
  avatar: string;
};
