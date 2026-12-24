import type { Store } from "./store.ts";

/** What the tool page shows. Anyone can see it without signing in. */
export async function toolPage(store: Store, code: string) {
  const tool = await store.tool(code);
  if (!tool) return null;
  const loan = await store.openLoan(code);
  return { code: tool.code, name: tool.name, status: tool.onHold ? "on hold" : loan ? "out" : "available", dueAt: loan?.dueAt ?? null };
}
