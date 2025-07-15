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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { trpc } from "@/trpc/client";
import { Team } from "@/types/sidebar";

export function TeamsTable() {
  const { data: teams } = trpc.team.list.useQuery<Team[]>();
  console.log({ teams });

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Name</TableHead>
          <TableHead>Members</TableHead>
          <TableHead>Created At</TableHead>
          <TableHead>Actions</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {teams?.map((team) => (
          <TableRow key={team.id}>
            <TableCell>{team.name}</TableCell>
            <TableCell>{team.members_count}</TableCell>
            <TableCell>{new Date(team.created_at).toLocaleString()}</TableCell>
            <TableCell>
              <Dialog>
                <DialogTrigger asChild>
                  <Button variant="outline" size="sm">
                    Add User
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader className="mb-3">
                    <DialogTitle>Add New User</DialogTitle>
                    <DialogDescription>
                      Add a user to {team.name}
                    </DialogDescription>
                  </DialogHeader>
                  <AddUserForm teamId={team.id} />
                </DialogContent>
              </Dialog>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
