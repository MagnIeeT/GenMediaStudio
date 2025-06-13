import { AppSidebar } from "@/components/app-sidebar";
import { Header } from "@/components/header";
import Provider from "@/components/provider";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import { auth } from "@/lib/auth";
import type { Metadata } from "next";
import { Inter } from "next/font/google";

import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "GenStudio",
  description: "Powered by Google Cloud Vertex AI",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const session = await auth();
  return (
    <html lang="en">
      <body className={`${inter.variable} antialiased dark`}>
        <Provider session={session}>
          <SidebarProvider>
            <AppSidebar session={session} />
            <SidebarInset>
              <Header />
              <div className="container flex flex-col gap-6 px-6 py-8 sm:px-10 lg:px-12">
                {children}
              </div>
            </SidebarInset>
          </SidebarProvider>
        </Provider>
      </body>
    </html>
  );
}
