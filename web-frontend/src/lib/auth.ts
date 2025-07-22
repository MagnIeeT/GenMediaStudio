import { trpc } from "@/trpc/proxy";
import NextAuth, { type DefaultSession } from "next-auth";
import Google from "next-auth/providers/google";

declare module "next-auth" {
  interface Session extends DefaultSession {
    metadata: {
      activeTeamId: string;
      firebaseUid: string;
      teamsCount: number;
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
  session: {
    strategy: "jwt",
  },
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
    jwt: async ({ token, user }) => {
      if (!user?.email) return token;
      try {
        const metadata = await trpc.user.getMetadata.query({
          email: user.email,
        });
        token.activeTeamId = metadata.activeTeamId;
        token.firebaseUid = metadata.firebaseUid;
        token.teamsCount = metadata.teamsCount;
        return token;
      } catch (error) {
        console.error("tRPC call failed during jwt callback:", error);
        return token;
      }
    },
    session: async ({ session, token }) => {
      if (token) {
        session.metadata = {
          activeTeamId: token.activeTeamId as string,
          firebaseUid: token.firebaseUid as string,
          teamsCount: token.teamsCount as number,
        };
      }
      return session;
    },
  },
});
