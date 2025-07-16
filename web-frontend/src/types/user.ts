import type { User } from "next-auth";

export type DBUser = User & {
  activeTeamId?: string;
  teams?: string[];
};
