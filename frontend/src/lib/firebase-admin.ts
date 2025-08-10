import type { ImageAd } from "@/types/image-ad";
import type { Product } from "@/types/products";
import type { Team } from "@/types/sidebar";
import type { Template } from "@/types/template";
import type { DBUser } from "@/types/user";
import { applicationDefault, getApps, initializeApp } from "firebase-admin/app";
import {
  FieldPath,
  FieldValue,
  getFirestore,
  type Timestamp,
} from "firebase-admin/firestore";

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
    // Collections
    teams: db.collection("teams"),
    users: db.collection("users"),

    // Subcollections
    imageAds: (teamId: string) =>
      db.collection("teams").doc(teamId).collection("image_ads"),
    templates: (teamId: string) =>
      db.collection("teams").doc(teamId).collection("templates"),
  };
}

// HELPERS: getOneDoc
export async function getOneDoc<T>(
  querySnapshot: FirebaseFirestore.Query<T>
): Promise<(T & { id: string }) | null> {
  const querySnap = await querySnapshot.limit(1).get();
  const doc = querySnap.docs[0];
  if (!doc) return null;
  return { ...doc.data(), id: doc.id };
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

// HELPERS: getManyDocs
export async function getManyDocs<T>(
  query: FirebaseFirestore.Query<T>
): Promise<(T & { id: string })[]> {
  const querySnap = await query.get();
  return querySnap.docs.map((doc) => ({ ...doc.data(), id: doc.id }));
}

export function FirestoreAdapter() {
  const C = collectionsFactory(db);
  return {
    async addUserToTeam(userId: string, teamId: string) {
      const userRef = C.users.doc(userId);
      await userRef.update({
        teams: FieldValue.arrayUnion(teamId),
      });
    },

    async createImageAd(
      teamId: string,
      ad: {
        templateId: string;
        adCopy: { headline: string; body: string; cta: string };
        image: string;
      }
    ) {
      const { id } = await C.imageAds(teamId).add({
        ...ad,
        createdAt: FieldValue.serverTimestamp(),
        updatedAt: FieldValue.serverTimestamp(),
      });
      return id;
    },

    async getImageAds(teamId: string) {
      const imageAdsColRef = C.imageAds(teamId);
      const imageAds = await getManyDocs(imageAdsColRef).then((ad) => {
        return ad.map(
          (ad) =>
            ({
              ...ad,
              createdAt: (ad.createdAt as Timestamp).toDate(),
              updatedAt: (ad.updatedAt as Timestamp).toDate(),
            } as ImageAd)
        );
      });

      return Promise.all(
        imageAds.map(async (ad) => {
          const template = await this.getTemplate(teamId, ad.templateId);
          return { ad, template };
        })
      );
    },

    async createProduct(teamId: string, product: Product) {
      const productsColRef = C.teams.doc(teamId).collection("products");
      const { id } = await productsColRef.add(product);
      return id;
    },

    async createTemplate(
      teamId: string,
      template: Omit<Template, "id" | "createdAt" | "updatedAt">
    ) {
      const { id } = await C.templates(teamId).add({
        ...template,
        createdAt: FieldValue.serverTimestamp(),
        updatedAt: FieldValue.serverTimestamp(),
      });
      return id;
    },

    async updateTemplate(
      teamId: string,
      templateId: string,
      template: Omit<Template, "id" | "createdAt" | "updatedAt">
    ) {
      await C.templates(teamId)
        .doc(templateId)
        .update({
          ...template,
          updatedAt: FieldValue.serverTimestamp(),
        });
    },

    async createTeam(team: { name: string; logo: string | null }) {
      const { id } = await C.teams.add({
        ...team,
        created_at: FieldValue.serverTimestamp(),
      });
      return id;
    },

    async createUser(userInit: DBUser) {
      const { id: userId } = await C.users.add(userInit);

      const user = await getDoc(C.users.doc(userId));
      if (!user) throw new Error("[createUser] Failed to fetch created user");

      return user;
    },

    async getProducts(teamId: string) {
      const productsColRef = C.teams
        .doc(teamId)
        .collection(
          "products"
        ) as FirebaseFirestore.CollectionReference<Product>;
      return await getManyDocs(productsColRef);
    },

    async getProduct(teamId: string, productId: string) {
      const productDocRef = C.teams
        .doc(teamId)
        .collection("products")
        .doc(productId) as FirebaseFirestore.DocumentReference<Product>;
      return await getDoc(productDocRef);
    },

    async getTemplates(teamId: string) {
      const templatesColRef = C.templates(teamId);
      return await getManyDocs(templatesColRef).then((templates) => {
        return templates.map(
          (template) =>
            ({
              ...template,
              createdAt: (template.createdAt as Timestamp).toDate(),
              updatedAt: (template.updatedAt as Timestamp).toDate(),
            } as Template)
        );
      });
    },

    async getTemplate(teamId: string, templateId: string) {
      const templateDocRef = C.templates(teamId).doc(templateId);
      return await getDoc(templateDocRef).then((template) => {
        return template
          ? ({
              ...template,
              createdAt: (template.createdAt as Timestamp).toDate(),
              updatedAt: (template.updatedAt as Timestamp).toDate(),
            } as Template)
          : null;
      });
    },

    async getTeams(ids: string[]) {
      if (!ids || ids.length === 0) return [];
      return await getManyDocs(
        C.teams.where(FieldPath.documentId(), "in", ids)
      ).then((teams) =>
        teams.map((team) => ({
          ...team,
          created_at: (team.created_at as Timestamp).toDate().toISOString(),
        }))
      );
    },

    async getTeamsWithMembers(ids: string[]) {
      if (!ids || ids.length === 0) return [];
      const teamsSnapshot = await C.teams
        .where(FieldPath.documentId(), "in", ids)
        .get();

      const teamsWithMemberCount: Team[] = await Promise.all(
        teamsSnapshot.docs.map(async (doc) => {
          const teamData = doc.data();
          const membersSnapshot = await C.users
            .where("teams", "array-contains", doc.id)
            .get();
          return {
            id: doc.id,
            name: teamData.name,
            logo: teamData.logo,
            members_count: membersSnapshot.size,
            created_at: (teamData.created_at as Timestamp).toDate(),
          };
        })
      );
      return teamsWithMemberCount;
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

    async updateUser(partialUser: Partial<DBUser>) {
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
