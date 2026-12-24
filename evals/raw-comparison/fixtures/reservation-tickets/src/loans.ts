import type { Member, Store } from "./store.ts";

const WEEK = 7 * 24 * 60 * 60 * 1000;

export async function borrow(store: Store, member: Member, code: string, now: Date) {
  const tool = await store.tool(code);
  if (!tool) return "no such tool";
  if (tool.onHold) return "on hold";
  if (await store.openLoan(code)) return "out";
  await store.addLoan({ id: crypto.randomUUID(), toolCode: code, memberId: member.id, paperName: null, borrowedAt: now.toISOString(), dueAt: new Date(now.getTime() + WEEK).toISOString(), returnedAt: null });
  return "borrowed";
}

export async function giveBack(store: Store, code: string, now: Date) {
  const loan = await store.openLoan(code);
  if (!loan) return "not out";
  await store.closeLoan(loan.id, now.toISOString());
  return "returned";
}

/** Adds a week. There is no limit. */
export async function renew(store: Store, member: Member, code: string) {
  const loan = await store.openLoan(code);
  if (!loan || loan.memberId !== member.id) return "not yours";
  await store.setDue(loan.id, new Date(new Date(loan.dueAt).getTime() + WEEK).toISOString());
  return "renewed";
}
