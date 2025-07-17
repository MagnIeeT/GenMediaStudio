import { MIME_TYPE_MAPPING } from "@/config/mime-type";
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result as string);
    reader.onerror = (error) => reject(error);
  });
}

export function getMimeTypeFromUri(uri: string): string {
  const extension = uri.split(".").pop()?.toLowerCase();
  if (extension && MIME_TYPE_MAPPING[extension]) {
    return MIME_TYPE_MAPPING[extension];
  }
  return "application/octet-stream";
}

export function processDataURL(dataURL: string) {
  const [metadata, base64Data] = dataURL.split(",");
  const mimeType = metadata.split(";")[0].split(":")[1];

  return {
    mimeType,
    base64: base64Data,
  };
}
