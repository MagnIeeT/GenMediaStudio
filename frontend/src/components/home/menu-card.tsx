import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import Link from "next/link";

interface MenuCardProps {
  href: string;
  icon: React.ElementType;
  name: string;
  description: string;
}

export function MenuCard({
  href,
  icon: Icon,
  name,
  description,
}: MenuCardProps) {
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
