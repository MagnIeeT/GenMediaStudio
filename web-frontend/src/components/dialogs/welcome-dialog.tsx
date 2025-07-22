"use client";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { signOut } from "next-auth/react";
import Link from "next/link";

export function WelcomeDialog() {
  return (
    <Dialog open>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Welcome to GenStudio!</DialogTitle>
          <DialogDescription>
            It looks like you&apos;re new here. You can create a new team or be
            invited to an existing one.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button asChild>
            <Link href="/teams/new">Create a team</Link>
          </Button>
          <Button variant="destructive" onClick={() => signOut()}>
            Log Out
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
