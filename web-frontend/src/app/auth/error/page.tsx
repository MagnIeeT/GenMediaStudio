import { buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import React, { Suspense } from "react";

/**
 * The following errors are passed as error query parameters to the default or overridden error page.
 * https://next-auth.js.org/configuration/pages#error-page
 */
export type ErrorType =
  | "default"
  | "configuration"
  | "accessdenied"
  | "verification";

interface ErrorView {
  status: number;
  heading: string;
  message: React.JSX.Element;
}

function Error({ searchParams }: { searchParams: { error?: string } }) {
  const errors: Record<ErrorType, ErrorView> = {
    default: {
      status: 200,
      heading: "Error",
      message: (
        <div>
          <p>Oops! A problem happened.</p>
          <p>
            We have let the team know about this. Sorry for the inconvenience.
          </p>
        </div>
      ),
    },
    configuration: {
      status: 500,
      heading: "Server error",
      message: (
        <div>
          <p>There is a problem with the server configuration.</p>
          <p>Check the server logs for more information.</p>
        </div>
      ),
    },
    accessdenied: {
      status: 403,
      heading: "Access Denied",
      message: (
        <div>
          <p>You do not have permission to sign in.</p>
          <p>Please contact the administrator.</p>
        </div>
      ),
    },
    verification: {
      status: 403,
      heading: "Unable to sign in",
      message: (
        <div>
          <p>The sign in link is no longer valid.</p>
          <p>It may have been used already or it may have expired.</p>
        </div>
      ),
    },
  };

  const errorType = searchParams["error"]?.toLowerCase() as ErrorType;
  const error = errors[errorType] || errors.default;
  return (
    <>
      <CardTitle className="text-center text-2xl">
        {error.status} - {error.heading}
      </CardTitle>
      <CardDescription className="text-center">{error.message}</CardDescription>
    </>
  );
}

export default async function ErrorPage(props: {
  searchParams: Promise<{ error?: string }>;
}) {
  const params = await props.searchParams;
  return (
    <div className="flex h-screen w-screen flex-col items-center justify-center bg-zinc-50 dark:bg-[rgb(14,14,16)]">
      <Card className="mx-auto max-w-sm w-full">
        <CardHeader>
          <Suspense fallback={null}>
            <Error searchParams={params} />
          </Suspense>
        </CardHeader>
        <CardContent className="text-center">
          <Link className={buttonVariants({ variant: "secondary" })} href="/">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to home
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
