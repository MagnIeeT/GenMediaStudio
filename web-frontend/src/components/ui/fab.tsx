import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import Link from "next/link";
import * as React from "react";

import { cn } from "@/lib/utils";
import { Tooltip, TooltipContent, TooltipTrigger } from "./tooltip";

const fabVariants = cva(
  "fixed z-50 inline-flex items-center justify-center whitespace-nowrap rounded-full text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 cursor-pointer disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground hover:bg-primary/90",
        destructive:
          "bg-destructive text-destructive-foreground hover:bg-destructive/90",
        outline:
          "border border-input bg-background hover:bg-accent hover:text-accent-foreground",
        secondary:
          "bg-secondary text-secondary-foreground hover:bg-secondary/80",
        ghost: "hover:bg-accent hover:text-accent-foreground",
        link: "text-primary underline-offset-4 hover:underline",
      },
      size: {
        default: "h-14 w-14",
        sm: "h-12 w-12 rounded-full",
        lg: "h-16 w-16 rounded-full",
      },
      position: {
        "bottom-right": "bottom-8 right-8",
        "bottom-left": "bottom-8 left-8",
        "top-right": "top-8 right-8",
        "top-left": "top-8 left-8",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
      position: "bottom-right",
    },
  }
);

export interface FabProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof fabVariants> {
  asChild?: boolean;
  tooltip?: string;
  href?: string;
}

const Fab = React.forwardRef<HTMLButtonElement, FabProps>(
  (
    {
      className,
      variant,
      size,
      position,
      asChild = false,
      tooltip,
      href,
      ...props
    },
    ref
  ) => {
    const Comp = asChild ? Slot : "button";
    const button = (
      <Comp
        className={cn(fabVariants({ variant, size, position, className }))}
        ref={ref}
        {...props}
      />
    );

    const buttonWithTooltip = tooltip ? (
      <Tooltip>
        <TooltipTrigger asChild>{button}</TooltipTrigger>
        <TooltipContent>
          <p>{tooltip}</p>
        </TooltipContent>
      </Tooltip>
    ) : (
      button
    );

    if (href) {
      return <Link href={href}>{buttonWithTooltip}</Link>;
    }

    return buttonWithTooltip;
  }
);
Fab.displayName = "Fab";

export { Fab, fabVariants };
