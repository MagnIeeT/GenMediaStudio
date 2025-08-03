import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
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
  onSave,
  name,
  onNameChange,
  disabled,
  placeholderExists,
}: {
  aspectRatio: number;
  setAspectRatio: (value: number) => void;
  onSave: () => void;
  name: string;
  onNameChange: (name: string) => void;
  disabled: boolean;
  placeholderExists: (placeholderType: string) => boolean;
}) {
  const allPlaceholdersExist =
    placeholderExists("headline") &&
    placeholderExists("body") &&
    placeholderExists("cta") &&
    placeholderExists("image");

  return (
    <header className="flex justify-between h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear border-b w-full p-4">
      <div className="flex items-center gap-2">
        <Input
          value={name}
          placeholder="Name"
          onChange={(e) => onNameChange(e.target.value)}
        />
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
        <Button onClick={onSave} disabled={disabled || !allPlaceholdersExist}>
          <Save /> Save
        </Button>
      </div>
    </header>
  );
}
