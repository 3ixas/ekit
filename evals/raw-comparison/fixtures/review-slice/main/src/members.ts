import type { Member, Store } from "./store.ts";

/** Everyone who hasn't left. */
export async function currentMembers(store: Store): Promise<Member[]> {
  return (await store.members()).filter((member) => member.leftAt === null);
}
