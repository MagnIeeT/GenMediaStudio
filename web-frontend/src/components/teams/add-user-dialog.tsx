"use client";

import { AddUserForm } from "@/components/teams/add-user-form";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

export function AddUserDialog({ teamId }: { teamId: string }) {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline">Add User</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader className="mb-3">
          <DialogTitle>Add New User</DialogTitle>
          <DialogDescription>Add a user to this team</DialogDescription>
        </DialogHeader>
        <AddUserForm teamId={teamId} />
      </DialogContent>
    </Dialog>
  );
}
