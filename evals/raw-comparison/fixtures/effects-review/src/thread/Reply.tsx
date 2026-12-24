import { Loader2 } from "lucide-react";

export function Reply({ text, isThinking }: { text: string; isThinking: boolean }) {
  if (isThinking) {
    return (
      <p role="status" className="flex items-center gap-2 text-sm">
        <Loader2 className="size-4 animate-spin" />
        Reading your notes…
      </p>
    );
  }
  return <p>{text}</p>;
}
