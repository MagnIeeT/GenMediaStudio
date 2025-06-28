import Link from "next/link";
import React from "react";
import { Button } from "./button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "./card";

interface NonIdealStateProps {
  icon?: React.ReactNode;
  title: string;
  description: React.ReactNode;
  action?: {
    label: string;
    href: string;
  };
}

function NonIdealState({
  icon,
  title,
  description,
  action,
}: NonIdealStateProps) {
  return (
    <Card className="w-full max-w-md mx-auto text-center">
      {icon && (
        <CardHeader>
          <div className="mx-auto">{icon}</div>
        </CardHeader>
      )}
      <CardContent>
        <CardTitle>{title}</CardTitle>
        <CardDescription className="mt-2">{description}</CardDescription>
      </CardContent>
      {action && (
        <CardFooter>
          <Button asChild className="w-full">
            <Link href={action.href}>{action.label}</Link>
          </Button>
        </CardFooter>
      )}
    </Card>
  );
}

export { NonIdealState };
