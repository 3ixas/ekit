import { Loader2 } from "lucide-react";
import { useState } from "react";

/** Saves to the browser's own storage, so it's done in a few milliseconds. */
export function ReminderSwitch({ on, save }: { on: boolean; save: (on: boolean) => Promise<void> }) {
  const [isLoading, setIsLoading] = useState(false);
  return (
    <button role="switch" aria-checked={on} onClick={async () => { setIsLoading(true); await save(!on); setIsLoading(false); }}>
      {isLoading ? <Loader2 className="size-4 animate-spin" /> : null}
      Remind me to study
    </button>
  );
}
