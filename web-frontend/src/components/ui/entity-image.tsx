"use client";

import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { ImageIcon } from "lucide-react";
import Image, { type ImageProps } from "next/image";
import { useEffect, useState } from "react";

interface EntityImageProps extends Omit<ImageProps, "src"> {
  src: string | undefined | null;
}

export function EntityImage({ src, alt, ...props }: EntityImageProps) {
  const [state, setState] = useState("loading");

  useEffect(() => setState("loading"), [src]);

  if (!src || state === "error") {
    return (
      <div className="w-full h-full bg-muted flex items-center justify-center">
        <ImageIcon className="w-16 h-16 text-muted-foreground" />
      </div>
    );
  }

  return (
    <>
      {state === "loading" && <Skeleton className="w-full h-full absolute" />}
      <Image
        src={src}
        alt={alt}
        {...props}
        onLoad={() => setState("success")}
        onError={() => setState("error")}
        className={cn(
          "transition-opacity duration-300",
          props.className,
          state === "loading" ? "opacity-0" : "opacity-100"
        )}
      />
    </>
  );
}
