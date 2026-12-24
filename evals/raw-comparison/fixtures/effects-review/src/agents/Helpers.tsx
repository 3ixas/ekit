import { Bot } from "lucide-react";

type Helper = { id: string; name: string; status: "idle" | "running" };

export function Helpers({ helpers }: { helpers: Helper[] }) {
  return (
    <ul>
      {helpers.map((helper) => (
        <li key={helper.id} className="flex items-center gap-2">
          <Bot className="size-8" />
          {helper.name}
          <span>{helper.status === "running" ? "Working" : "Resting"}</span>
        </li>
      ))}
    </ul>
  );
}
