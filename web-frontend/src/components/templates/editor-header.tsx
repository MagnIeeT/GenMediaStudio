import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Save } from "lucide-react";

export function EditorHeader({
  aspectRatio,
  setAspectRatio,
}: {
  aspectRatio: number;
  setAspectRatio: (value: number) => void;
}) {
  return (
    <header className="flex justify-between h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear border-b w-full p-4">
      <div>
        <Select
          value={aspectRatio?.toString()}
          onValueChange={(value) => setAspectRatio(parseFloat(value))}
        >
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Select an aspect ratio" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={(9 / 16).toString()}>9:16 (Story)</SelectItem>
            <SelectItem value={(16 / 9).toString()}>
              16:9 (Landscape)
            </SelectItem>
            <SelectItem value={(1 / 1).toString()}>1:1 (Square)</SelectItem>
            <SelectItem value={(4 / 3).toString()}>4:3 (Classic)</SelectItem>
            <SelectItem value={(3 / 4).toString()}>3:4 (Portrait)</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div>
        <Button>
          <Save /> Save
        </Button>
      </div>
    </header>
  );
}
