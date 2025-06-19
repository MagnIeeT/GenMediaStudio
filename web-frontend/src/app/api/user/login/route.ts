import { FirestoreAdapter } from "@/lib/firebase-admin";
import type { User } from "next-auth";
import { NextRequest, NextResponse } from "next/server";

const adapter = FirestoreAdapter();

export async function POST(req: NextRequest) {
  try {
    const user = (await req.json()) as User;
    if (user.email) {
      const dbUser = await adapter.getUserByEmail(user.email);
      if (!dbUser) {
        await adapter.createUser(user);
      }
    }
    return NextResponse.json({ isAllowed: true });
  } catch (error) {
    console.error(error);
    return NextResponse.json({ isAllowed: false });
  }
}
