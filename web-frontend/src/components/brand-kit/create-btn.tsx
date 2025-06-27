import Link from "next/link";
import { Button } from "../ui/button";
import { Plus } from "lucide-react";

export default function CreateBrandKitBtn() {
  return (
    <Link href="/brand-kit/new">
      <Button
        className="fixed bottom-8 right-8 rounded-2xl flex items-center justify-center w-14 h-14 shadow-2xl shadow-black cursor-pointer"
        size="icon"
        title="Create Brand Kit"
      >
        <Plus className="size-7" />
      </Button>
    </Link>
  );
}
