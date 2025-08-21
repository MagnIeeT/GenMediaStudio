import { MenuCard } from "@/components/home/menu-card";
import { TitleBar } from "@/components/title-bar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { auth } from "@/lib/auth";
import type { MenuGroup } from "@/types/home";
import {
  Box,
  FilePlus,
  Film,
  Frame,
  Images,
  LayoutTemplate,
  Megaphone,
  Shirt,
  Sparkles,
} from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Home",
};

const OPTIONS: MenuGroup[] = [
  {
    title: "Advertising",
    icon: Megaphone,
    items: [
      {
        name: "Brand Kit",
        description: "Create a new brand kit to represent your brand.",
        icon: Frame,
        href: "/brand-kit/new",
      },
      {
        name: "Template",
        description: "Create a new template from scratch.",
        icon: LayoutTemplate,
        href: "/templates/new",
      },
      {
        name: "Image Ad",
        description: "Create a new image ad from template.",
        icon: FilePlus,
        href: "/ads/image-ads/new",
      },
      {
        name: "Video Ad",
        description: "Create a new video ad from simple prompts.",
        icon: Film,
        href: "/ads/video-ads/new",
      },
    ],
  },
  {
    title: "Catalog",
    icon: Images,
    items: [
      {
        name: "Add New Model",
        description: "Add a new model to your assets.",
        icon: Box,
        href: "/assets/models/new",
      },
      {
        name: "Add New Product",
        description: "Add a new product to your assets.",
        icon: Box,
        href: "/assets/products/new",
      },
      {
        name: "Product Photoshoot",
        description: "Generate professional product photos in minutes.",
        icon: Sparkles,
        href: "/catalog/photoshoot/new",
      },
      {
        name: "Model Photoshoot",
        description: "Generate professional model photos in minutes.",
        icon: Sparkles,
        href: "/catalog/photoshoot/new-model",
      },
      {
        name: "Virtual Try-On",
        description: "Allow customers to try on your products virtually.",
        icon: Shirt,
        href: "/catalog/vton/new",
      },
      {
        name: "Contextualization",
        description: "Place your products in any environment.",
        icon: Box,
        href: "/catalog/ctx/new",
      },
      {
        name: "Video",
        description: "Create a video of your products.",
        icon: Film,
        href: "/catalog/videos/new",
      },
    ],
  },
];

export default async function Page() {
  const session = await auth();
  return (
    <>
      <TitleBar
        title={`Welcome back, ${session?.user?.name?.split(" ")[0]}!`}
        description="Ready to create something amazing today?"
      />
      {OPTIONS.map((option, i) => (
        <Card className="@container bg-zinc-50 dark:bg-zinc-900/50" key={i}>
          <CardHeader>
            <CardTitle className="flex items-center">
              <option.icon className="mr-2" /> {option.title}
            </CardTitle>
          </CardHeader>
          <CardContent className="grid gap-4 @lg:grid-cols-2 @2xl:grid-cols-3">
            {option.items.map((option) => (
              <MenuCard key={option.name} {...option} />
            ))}
          </CardContent>
        </Card>
      ))}
    </>
  );
}
