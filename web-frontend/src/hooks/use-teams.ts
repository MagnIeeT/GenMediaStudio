import { clientDb } from "@/lib/firebase";
import type { Team } from "@/types/sidebar";
import {
  collection,
  doc,
  documentId,
  query,
  Timestamp,
  where,
  type DocumentData,
  type QueryDocumentSnapshot,
} from "firebase/firestore";
import { useSession } from "next-auth/react";
import { useCollection, useDocumentData } from "react-firebase-hooks/firestore";

const teamConverter = {
  toFirestore(doc: Team): DocumentData {
    return {
      ...doc,
      created_at: Timestamp.fromDate(doc.created_at),
    };
  },
  fromFirestore(snapshot: QueryDocumentSnapshot): Team {
    return {
      ...snapshot.data(),
      created_at: snapshot.data().created_at.toDate(),
      id: snapshot.id,
    } as Team;
  },
};

export default function useTeams() {
  const { data: session } = useSession();
  const id = session?.metadata?.firebaseUid ?? "";

  const [userDoc, userLoading, userError] = useDocumentData(
    id ? doc(clientDb, "users", id) : null
  );
  const teamIds = userDoc?.teams;

  const [value, loading, error] = useCollection(
    teamIds?.length > 0
      ? query(
          collection(clientDb, "teams"),
          where(documentId(), "in", teamIds)
        ).withConverter(teamConverter)
      : null
  );
  const teams: Team[] | undefined = value?.docs.map(
    (doc: QueryDocumentSnapshot<Team>) => doc.data()
  );
  return {
    teams: teams || [],
    activeTeam: teams?.find((team) => team.id === userDoc?.activeTeamId),
    loading: loading || userLoading,
    error: error || userError,
  };
}
