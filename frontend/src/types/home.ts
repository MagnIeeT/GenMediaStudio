import type { Route } from "next";

export interface MenuItem {
  name: string;
  description: string;
  href: Route;
  icon: React.ElementType;
}

export interface MenuGroup {
  title: string;
  icon: React.ElementType;
  items: MenuItem[];
}
