import { useState } from "react";

export function Composer({ status, onAsk }: { status: "ready" | "streaming"; onAsk: (question: string) => void }) {
  const [question, setQuestion] = useState("");
  return (
    <form className="rounded-2xl border bg-white p-3 dark:bg-zinc-900" onSubmit={(event) => { event.preventDefault(); onAsk(question); }}>
      <textarea value={question} onChange={(event) => setQuestion(event.target.value)} aria-label="Your question" placeholder="Ask about your notes" />
      <button disabled={status === "streaming"}>Ask</button>
    </form>
  );
}
