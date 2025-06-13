import NextAuth from "next-auth";
import CredentialsProvider from "next-auth/providers/credentials";

export const { auth, handlers, signIn, signOut } = NextAuth({
  providers: [
    CredentialsProvider({
      name: "Alchemy ID",
      credentials: {
        username: {
          label: "Username",
          type: "text",
          placeholder: "hannah.nichols@example.com",
        },
        password: { label: "Password", type: "password" },
      },
      async authorize(credentials) {
        const user = {
          id: "1",
          name: "Hannah Nichols",
          email: "hannah.nichols@example.com",
          image: "https://randomuser.me/api/portraits/thumb/women/75.jpg",
        };
        if (
          credentials?.username === process.env.AUTH_USERNAME &&
          credentials?.password === process.env.AUTH_PASSWORD
        ) {
          return user;
        } else {
          return null;
        }
      },
    }),
  ],
  callbacks: {
    authorized({ auth }) {
      return !!auth && !!auth.user;
    },
  },
});
