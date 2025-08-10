"use server";

import { FirestoreAdapter } from "@/lib/firebase-admin";
import { revalidatePath } from "next/cache";
import { getActiveTeamId } from "./cookie";

export async function createImageAd(ad: {
  templateId: string;
  adCopy: {
    headline: string;
    body: string;
    cta: string;
  };
  image: string;
}) {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  const id = await db.createImageAd(teamId, ad);

  revalidatePath(`/ads/image-ads`);

  return { id };
}

export async function getImageAds() {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  return await db.getImageAds(teamId);
}
