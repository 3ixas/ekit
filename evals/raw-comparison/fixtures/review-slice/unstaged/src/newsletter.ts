import type { Member } from "./store.ts";

// Trying out: only members who joined the new site.
export const newsletterTo = (members: Member[]): string[] => members.filter((member) => member.legacyRef = null).map((member) => member.email);
