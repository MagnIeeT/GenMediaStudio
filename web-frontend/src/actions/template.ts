"use server";

import { FirestoreAdapter } from "@/lib/firebase-admin";
import { Template } from "@/types/template";
import { getActiveTeamId } from "./cookie";

export async function createTemplate(
  template: Omit<Template, "id" | "createdAt" | "updatedAt">
) {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  return await db.createTemplate(teamId, template);
}

export async function getTemplates() {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  return await db.getTemplates(teamId);
}

export async function getTemplate(templateId: string) {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  return await db.getTemplate(teamId, templateId);
}

export async function updateTemplate(
  templateId: string,
  template: Omit<Template, "id" | "createdAt" | "updatedAt">
) {
  const teamId = await getActiveTeamId();
  const db = FirestoreAdapter();
  return await db.updateTemplate(teamId, templateId, template);
}
