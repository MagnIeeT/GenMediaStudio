"use client";

import { createPortal } from "react-dom";
import { useEffect, useRef, type ElementRef } from "react";
import { useRouter } from "next/navigation";
import { X } from "lucide-react";

export default function Modal({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const dialogRef = useRef<ElementRef<"dialog">>(null);

  useEffect(() => {
    if (!dialogRef.current?.open) {
      dialogRef.current?.showModal();
      dialogRef.current?.focus();
    }
  }, []);

  function onDismiss() {
    router.back();
  }

  return createPortal(
    <div className="absolute bottom-0 left-0 right-0 top-0 flex items-center justify-center bg-black/30 dark:bg-black/70 duration-300 animate-in fade-in">
      <dialog
        className="relative bg-transparent duration-300 animate-in slide-in-from-bottom-2 shadow-lg m-auto"
        onClose={onDismiss}
        ref={dialogRef}
      >
        <span
          className="absolute right-3 top-3 flex cursor-pointer justify-end"
          onClick={onDismiss}
        >
          <X className="h-5 w-5 dark:text-white" />
        </span>
        {children}
      </dialog>
    </div>,
    document.getElementById("modal-root")!
  );
}
