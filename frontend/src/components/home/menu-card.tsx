import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { MenuItem } from "@/types/home";
import Link from "next/link";

export function MenuCard({ href, icon: Icon, name, description }: MenuItem) {
  return (
    <Link href={href}>
      <Card className="h-full hover:border-blue-500 transition-colors">
        <CardHeader>
          <Icon className="mb-2" />
          <CardTitle>{name}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </CardHeader>
      </Card>
    </Link>
  );
}
