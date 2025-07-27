"use client";

import { setTeamState } from "@/actions/cookie";
import type { TeamState } from "@/types/team";
import { createContext, useContext, useState } from "react";

interface TeamContextType {
  activeTeam: TeamState | null;
  onTeamChange: (team: TeamState) => void;
}

const TeamContext = createContext<TeamContextType | undefined>(undefined);

export function TeamProvider({
  children,
  initialTeam,
}: {
  children: React.ReactNode;
  initialTeam: TeamState | null;
}) {
  const [activeTeam, setActiveTeam] = useState<TeamState | null>(initialTeam);

  function onTeamChange(team: TeamState) {
    setTeamState(team.id, team.name);
    setActiveTeam(team);
  }

  return (
    <TeamContext.Provider value={{ activeTeam, onTeamChange }}>
      {children}
    </TeamContext.Provider>
  );
}

export function useTeam() {
  const context = useContext(TeamContext);
  if (context === undefined) {
    throw new Error("useTeam must be used within a TeamProvider");
  }
  return context;
}
