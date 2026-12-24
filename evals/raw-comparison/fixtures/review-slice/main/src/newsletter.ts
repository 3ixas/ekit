import type { Member } from "./store.ts";

export const newsletterTo = (members: Member[]): string[] => members.filter((member) => member.leftAt === null).map((member) => member.email);
