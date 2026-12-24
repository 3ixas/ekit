import { currentMembers } from "./members.ts";
import type { Store } from "./store.ts";

/** The list the insurer gets on the 1st. */
export async function insuranceList(store: Store): Promise<string[]> {
  return (await currentMembers(store)).map((member) => `${member.legacyRef ?? member.id},${member.name}`);
}
