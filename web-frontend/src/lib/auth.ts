import { trpc } from "@/trpc/proxy";
import type { Team } from "@/types/sidebar";
import NextAuth, { type DefaultSession } from "next-auth";
import Google from "next-auth/providers/google";

declare module "next-auth" {
  interface Session extends DefaultSession {
    metadata: {
      activeTeamId: string;
      firebaseUid: string;
      teams: Team[];
    };
  }
}

export const { auth, handlers, signIn, signOut } = NextAuth({
  pages: {
    signIn: "/auth",
    error: "/auth/error",
  },
  providers: [
    Google({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
  ],
  callbacks: {
    authorized({ auth }) {
      return !!auth && !!auth.user;
    },
    signIn: async ({ user, account }) => {
      if (!user.email?.endsWith("@google.com")) return false;
      if (!account) return false;

      try {
        const result = await trpc.user.login.mutate({
          activeTeamId: "",
          email: user.email,
          id: account.providerAccountId,
          image: user.image,
          name: user.name,
          teams: [],
        });
        return result.isAllowed;
      } catch (error) {
        console.error("tRPC call failed during signIn callback:", error);
        return false;
      }
    },
    session: async ({ session }) => {
      if (!session.user?.email) return session;

      try {
        const metadata = await trpc.user.getMetadata.query({
          email: session.user.email,
        });
        return { ...session, metadata };
      } catch (error) {
        console.error("tRPC call failed during session callback:", error);
        return session;
      }
    },
  },
});
