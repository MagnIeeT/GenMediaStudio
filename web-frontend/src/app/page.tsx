import GoogleLogo from "@/components/assets/google-logo";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { RocketIcon } from "lucide-react";
import Link from "next/link";

const USER_JOURNEYS = [
  {
    subtitle: "User Journey 1",
    title: "Creative Lead",
    content: [
      "Generate diverse sets of on-brand images for new campaign themes.",
      "Concept and outline short thematic videos using a storyboard creator.",
      "Produce voiceovers from text scripts for video content.",
      "Assemble images, voiceovers, and text overlays into videos.",
      "Apply brand elements like logos, fonts, and colors to assets.",
    ],
  },
  {
    subtitle: "User Journey 2",
    title: "Global Campaign Manager",
    content: [
      "Access and manage approved global campaign master assets.",
      "Adapt global images for specific regional markets (e.g., changing landmarks, localizing text and imagery).",
      "Localize video content by replacing specific scenes with region-specific visuals.",
      "Update on-screen text overlays with local translations.",
      "Generate localized voiceovers for video assets.",
    ],
  },
  {
    subtitle: "User Journey 3",
    title: "Product Marketing Manager",
    content: [
      "Generate core images and short video snippets for new product launches or feature updates.",
      "Create multiple image ad variations for A/B testing with different messaging and visuals.",
      "Produce various short video ad variations for A/B testing, incorporating dynamic text and diverse voiceovers.",
      "Export and name ad variations according to A/B testing conventions.",
    ],
  },
];

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col place-content-center items-center justify-center bg-white text-sm text-black antialiased dark:bg-black dark:text-white sm:text-base">
      <div className="flex flex-1 flex-col gap-y-16 py-14">
        <div className="mb-4 flex flex-col items-center justify-center gap-y-4">
          <GoogleLogo className="mb-4" width={64} height={64} />
          <h1 className="text-center text-4xl font-semibold text-black dark:text-white sm:text-5xl">
            Welcome to GenStudio!
          </h1>
          <h2 className="text-center text-lg text-zinc-700 dark:text-zinc-400">
            Modern Creative Workspace powered by Generative AI
          </h2>
        </div>

        <div className="grid max-w-[960px] grid-cols-2 gap-6 px-4 lg:grid-cols-3">
          {/* Get Started */}
          <div className="col-span-2 rounded-xl border-2 border-transparent bg-gradient-to-r from-amber-500 to-violet-500 bg-origin-border lg:col-span-3">
            <div className="rounded-xl bg-zinc-50 dark:bg-zinc-900 py-6">
              <div className="flex w-full justify-center">
                <RocketIcon className="h-10 w-10" />
              </div>
              <div className="z-10 flex flex-col items-center gap-y-4 rounded-xl p-4 sm:px-28">
                <h2 className="text-2xl font-semibold text-black dark:text-white">
                  Get started
                </h2>
                <p className="text-center">
                  This demo consists of user journeys that are powered by Google
                  Cloud AI products. You can try out each User Journey in the
                  real time demonstration.
                </p>
              </div>
              <div className="flex w-full gap-2 justify-center">
                <Link
                  className={cn(
                    buttonVariants({
                      className:
                        "bg-gradient-to-r from-amber-500 to-violet-500 text-black",
                    })
                  )}
                  href="/home"
                >
                  Enter Demo
                </Link>
              </div>
            </div>
          </div>

          {/* User Journeys */}
          {USER_JOURNEYS.map((u, i) => (
            <div
              className="col-span-2 items-center justify-center rounded-xl border border-zinc-200 dark:border-zinc-800 text-black dark:text-white sm:col-span-1 sm:min-h-[220px] md:min-h-[180px] lg:col-span-1 lg:min-h-min"
              key={i}
            >
              <div className="flex justify-center gap-x-4 rounded-xl bg-white px-5 py-6 dark:border-none dark:bg-zinc-900 sm:min-h-[220px] md:min-h-[180px] lg:min-h-full">
                <div className="space-y flex flex-col text-black dark:text-white">
                  <h4 className="text-zinc-600 dark:text-zinc-400">
                    {u.subtitle}
                  </h4>
                  <h3 className="mb-4 text-xl font-semibold">{u.title}</h3>
                  <ul className="list-disc pl-4 text-zinc-700 dark:text-zinc-300">
                    {u.content.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <footer className="flex h-[70px] w-full items-center justify-center border-t border-gray-200 bg-white dark:border-gray-900 dark:bg-black">
        <span className="text-sm text-gray-700 dark:text-gray-300">
          © 2025 Project Alchemy Team
        </span>
      </footer>
    </div>
  );
}
