"use client";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { UploadCloud, X } from "lucide-react";
import Image from "next/image";
import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Input } from "./input";

interface FileUploaderProps {
  onUpload: (base64: string) => void;
  value?: string;
}

export function FileUploader({ onUpload, value }: FileUploaderProps) {
  const [preview, setPreview] = useState<string | null>(value || null);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
          const base64 = e.target?.result as string;
          onUpload(base64);
          setPreview(base64);
        };
        reader.readAsDataURL(file);
      }
    },
    [onUpload]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [] },
    multiple: false,
  });

  function onRemove() {
    setPreview(null);
  }

  return preview ? (
    <div className="relative flex flex-1 h-full">
      <Image
        alt="Preview"
        className="w-auto h-full max-h-64 rounded-sm"
        src={preview}
        width={128}
        height={128}
      />
      <Button
        variant="destructive"
        size="icon"
        className="absolute top-2 left-2"
        onClick={onRemove}
      >
        <X className="h-4 w-4" />
      </Button>
    </div>
  ) : (
    <div
      {...getRootProps()}
      className={cn(
        "border-[1.5px] border-dashed rounded-md p-8 text-center cursor-pointer",
        isDragActive ? "border-primary" : "border-gray-500"
      )}
    >
      <Input {...getInputProps()} />
      <UploadCloud className="mx-auto h-12 w-12 text-gray-400" />
      <p className="mt-2 text-sm text-gray-600">
        {isDragActive
          ? "Drop the files here ..."
          : "Drag & drop some files here, or click to select files"}
      </p>
    </div>
  );
}
