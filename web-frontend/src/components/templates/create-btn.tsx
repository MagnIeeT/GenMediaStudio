import Link from "next/link";
import { Button } from "../ui/button";
import { Plus } from "lucide-react";

export default function CreateTemplateBtn() {
  return (
    <Link href="/templates/new">
      <Button
        className="fixed bottom-8 right-8 rounded-2xl flex items-center justify-center w-14 h-14 shadow-2xl shadow-black cursor-pointer"
        size="icon"
        title="Create Template"
      >
        <Plus className="size-7" />
      </Button>
    </Link>
  );
}
