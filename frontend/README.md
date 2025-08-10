# GenStudio - Web Frontend

GenStudio is a modern creative workspace powered by Google Cloud Vertex AI. It provides tools for brand management, creative asset generation, and project collaboration—all in a single, elegant interface.

## Features

- **Brand Kit:** Manage your color palettes, logos, and typography.
- **Templates:** Create and organize reusable creative templates with a powerful editor.
- **Asset Management:** Upload and manage your products and models.
- **AI-Powered Generation:**
  - **Product Photoshoot:** Create realistic product photos in various scenes.
  - **Product Contextualization:** Place your products in new contexts.
  - **Virtual Try-On (VTON):** Allow users to virtually try on your products.
  - **Image Ads & Video Ads:** Generate engaging ads for your products.
- **Team Collaboration:** Manage teams and users.

## Tech Stack

- **Framework:** [Next.js](https://nextjs.org) (App Router)
- **Language:** [TypeScript](https://www.typescriptlang.org/)
- **Styling:** [Tailwind CSS](https://tailwindcss.com)
- **UI Components:** [shadcn/ui](https://ui.shadcn.com/), [Radix UI](https://www.radix-ui.com), [Lucide Icons](https://lucide.dev/)
- **API:** [tRPC](https://trpc.io/) for type-safe APIs.
- **Authentication:** [Auth.js](https://authjs.dev/)
- **State Management:** [Zustand](https://github.com/pmndrs/zustand)
- **Canvas/Editor:** [Konva](https://konvajs.org/)
- **Backend Services:** [Firebase](https://firebase.google.com/), [Google Cloud Vertex AI](https://cloud.google.com/vertex-ai)
- **Testing:** [Vitest](https://vitest.dev/) (Unit), [Playwright](https://playwright.dev/) (E2E)
- **Schema Validation:** [Zod](https://zod.dev/)

## Getting Started

Install dependencies and run the development server:

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the app.

## Folder Structure

- `src/app/(admin)`: Main application pages for different features.
- `src/app/api`: API routes, including tRPC and auth.
- `src/components`: Shared React components, organized by feature.
- `src/actions`: Server-side actions.
- `src/trpc`: tRPC client, server, and router configuration.
- `src/lib`: Utility functions and libraries (e.g., Firebase, auth).
- `src/hooks`: Custom React hooks.
- `src/store`: Zustand state management stores.
- `src/types`: TypeScript type definitions.
- `e2e`: Playwright end-to-end tests.
