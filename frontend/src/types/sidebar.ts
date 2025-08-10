import type { LucideIcon } from "lucide-react";

export type NavItem = {
  title: string;
  url: string;
  icon?: LucideIcon;
  isActive?: boolean;
  items?: NavItem[];
};

export type ProjectItem = {
  name: string;
  url: string;
  icon: LucideIcon;
};

export type Team = {
  created_at: Date;
  id: string;
  logo: string | null;
  members_count: number;
  name: string;
};
