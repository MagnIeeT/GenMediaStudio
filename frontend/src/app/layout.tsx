import { ThemeProvider } from "@/components/layout/theme-provider";
import Provider from "@/components/provider";
import { Toaster } from "@/components/ui/sonner";
import { WebVitals } from "@/components/web-vitals";
import { auth } from "@/lib/auth";
import { cn } from "@/lib/utils";
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { cookies } from "next/headers";

import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: {
    template: "%s | GenStudio",
    default: "GenStudio",
  },
  description: "A modern creative workspace powered by Google Cloud Vertex AI.",
};

export default async function RootLayout({
  children,
  modal,
}: Readonly<{
  children: React.ReactNode;
  modal: React.ReactNode;
}>) {
  const session = await auth();
  const teamStateCookie = (await cookies()).get("team_state")?.value;
  const initialTeam = teamStateCookie ? JSON.parse(teamStateCookie) : null;
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={cn(inter.variable, "antialiased")}>
        <Provider initialTeam={initialTeam} session={session}>
          <ThemeProvider
            attribute="class"
            defaultTheme="system"
            enableSystem
            disableTransitionOnChange
          >
            {children}
            {modal}
            <div id="modal-root" />
            <Toaster />
            <WebVitals />
          </ThemeProvider>
        </Provider>
      </body>
    </html>
  );
}
