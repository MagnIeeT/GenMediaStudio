import { cn, getMimeTypeFromUri, processDataURL } from "@/lib/utils";
import { describe, expect, test } from "vitest";

describe("cn", () => {
  test("should merge class names correctly", () => {
    expect(cn("bg-red-500", "text-white")).toBe("bg-red-500 text-white");
  });

  test("should handle conditional class names", () => {
    expect(cn("bg-red-500", { "text-white": true })).toBe(
      "bg-red-500 text-white"
    );
    expect(cn("bg-red-500", { "text-white": false })).toBe("bg-red-500");
  });

  test("should override conflicting class names", () => {
    expect(cn("bg-red-500", "bg-blue-500")).toBe("bg-blue-500");
  });
});

describe("getMimeTypeFromUri", () => {
  test("should return the correct MIME type for a known extension", () => {
    expect(getMimeTypeFromUri("image.jpg")).toBe("image/jpeg");
    expect(getMimeTypeFromUri("video.mp4")).toBe("video/mp4");
  });

  test("should be case-insensitive", () => {
    expect(getMimeTypeFromUri("image.JPG")).toBe("image/jpeg");
  });

  test("should return a default MIME type for an unknown extension", () => {
    expect(getMimeTypeFromUri("document.pdf")).toBe("application/octet-stream");
  });
});

describe("processDataURL", () => {
  test("should process a data URL correctly", () => {
    const dataURL = "data:image/png;base64,sample_base64";
    const { mimeType, base64 } = processDataURL(dataURL);
    expect(mimeType).toBe("image/png");
    expect(base64).toBe("sample_base64");
  });
});
