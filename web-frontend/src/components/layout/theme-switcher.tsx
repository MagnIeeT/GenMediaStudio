"use client";

import { Button } from "@/components/ui/button";
import { Monitor, Moon, Sun } from "lucide-react";
import { useTheme } from "next-themes";
import { useEffect, useState } from "react";

const THEMES = {
  system: { icon: Monitor, next: "light" },
  light: { icon: Sun, next: "dark" },
  dark: { icon: Moon, next: "system" },
};
type Theme = keyof typeof THEMES;

export default function ThemeSwitcher() {
  const [mounted, setMounted] = useState(false);
  const { theme, setTheme } = useTheme();

  useEffect(() => setMounted(true), []);
  if (!mounted) return null;

  const selectedTheme = THEMES[theme as Theme] || THEMES.system;
  return (
    <Button
      aria-label="Change theme"
      className="px-2.5"
      onClick={() => setTheme(selectedTheme.next)}
      title="Change theme"
      variant="ghost"
    >
      <selectedTheme.icon className="h-5 w-5" />
    </Button>
  );
}
