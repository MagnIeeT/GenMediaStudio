import { applicationDefault, getApps, initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";
import type { User } from "next-auth";

export const adminApp =
  getApps().length === 0
    ? initializeApp({
        credential: applicationDefault(),
        projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
      })
    : getApps()[0];
export const db = getFirestore(adminApp);

// HELPERS: initialize collections
export function collectionsFactory(db: FirebaseFirestore.Firestore) {
  return {
    users: db.collection("users"),
  };
}

// HELPERS: getOneDoc
export async function getOneDoc<T>(
  querySnapshot: FirebaseFirestore.Query<T>
): Promise<T | null> {
  const querySnap = await querySnapshot.limit(1).get();
  return querySnap.docs[0]?.data() ?? null;
}

// HELPERS: getOneDocId
export async function getOneDocId<T>(
  querySnapshot: FirebaseFirestore.Query<T>
): Promise<string | null> {
  const querySnap = await querySnapshot.limit(1).get();
  return querySnap.docs[0]?.id ?? null;
}

// HELPERS: deleteDocs
export async function deleteDocs<T>(
  querySnapshot: FirebaseFirestore.Query<T>
): Promise<void> {
  const querySnap = await querySnapshot.get();
  for (const doc of querySnap.docs) {
    await doc.ref.delete();
  }
}

// HELPERS: getDoc
export async function getDoc<T>(
  docRef: FirebaseFirestore.DocumentReference<T>
): Promise<T | null> {
  const docSnap = await docRef.get();
  return docSnap.data() ?? null;
}

export function FirestoreAdapter() {
  const C = collectionsFactory(db);
  return {
    async createUser(userInit: User) {
      const { id: userId } = await C.users.add(userInit);

      const user = await getDoc(C.users.doc(userId));
      if (!user) throw new Error("[createUser] Failed to fetch created user");

      return user;
    },

    async getUser(id: string) {
      return await getDoc(C.users.doc(id));
    },

    async getUserByEmail(email: string) {
      return await getOneDoc(C.users.where("email", "==", email));
    },

    async getUserIdByEmail(email: string) {
      return await getOneDocId(C.users.where("email", "==", email));
    },

    async getBrandingSettingsByUserId(id: string) {
      return await getDoc(
        C.users.doc(id).collection("settings").doc("branding")
      );
    },

    async updateUser(partialUser: Partial<User>) {
      if (!partialUser.id) throw new Error("[updateUser] Missing id");

      const userRef = C.users.doc(partialUser.id);
      await userRef.set(partialUser, { merge: true });

      const user = await getDoc(userRef);
      if (!user) throw new Error("[updateUser] Failed to fetch updated user");

      return user;
    },

    async deleteUser(userId: string) {
      await db.runTransaction(async (transaction) => {
        transaction.delete(C.users.doc(userId));
      });
    },
  };
}
