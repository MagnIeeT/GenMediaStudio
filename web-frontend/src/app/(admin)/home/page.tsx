import { Chatbot } from "@/components/chat";
import { TitleBar } from "@/components/title-bar";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { auth } from "@/lib/auth";
import { formatRelativeTime } from "@/lib/date";
import {
  History,
  Image as ImageIcon,
  MegaphoneIcon,
  Rocket,
} from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Home",
};

const RECENT_ACTIVITIES = [
  {
    text: 'Generated: "Cyberpunk sneaker ad"',
    time: new Date("2025-07-13T08:00:00Z"),
    href: "#",
  },
  {
    text: 'Edited: "Summer dress VTON"',
    time: new Date("2025-07-12T10:00:00Z"),
    href: "#",
  },
  {
    text: 'Created: "Holiday Sale Template"',
    time: new Date("2025-07-10T18:30:00Z"),
    href: "#",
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
      <Card className="col-span-4">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Rocket className="mr-2" /> Quick Start
          </CardTitle>
        </CardHeader>
        <CardContent className="flex gap-4">
          <Button>
            <MegaphoneIcon className="mr-1" /> Create New Ad
          </Button>
          <Button variant="outline">
            <ImageIcon className="mr-1" /> Generate Product Image
          </Button>
        </CardContent>
      </Card>
      <Card className="col-span-3">
        <CardHeader>
          <CardTitle className="flex items-center">
            <History className="mr-2" /> Recent Activity
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2">
            {RECENT_ACTIVITIES.map((activity, index) => (
              <li key={index}>
                <Link href={activity.href} className="hover:underline">
                  {activity.text}
                </Link>{" "}
                -{" "}
                <span className="text-muted-foreground">
                  {formatRelativeTime(activity.time)}
                </span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
      <Chatbot />
    </>
  );
}
