import NextAuth from "next-auth";
import Google from "next-auth/providers/google";
import { serverTrpc } from "./trpc/server-client";

export const { auth, handlers, signIn, signOut } = NextAuth({
  pages: {
    signIn: "/auth",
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
        const result = await serverTrpc.user.login.mutate({
          id: account.providerAccountId,
          email: user.email,
          name: user.name,
          image: user.image,
        });
        return result.isAllowed;
      } catch (error) {
        console.error("tRPC call failed during signIn:", error);
        return false;
      }
    },
  },
});
