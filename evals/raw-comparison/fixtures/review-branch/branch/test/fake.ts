import type { Email, Hold, Loan, Log, Member, Store } from "../src/store.ts";

export function fakeStore(seed: { members?: Member[]; loans?: Loan[]; holds?: Hold[] } = {}): Store & { all: { members: Member[]; loans: Loan[]; holds: Hold[] } } {
  const all = { members: seed.members ?? [], loans: seed.loans ?? [], holds: seed.holds ?? [] };
  const change = <T extends { id: string }>(rows: T[], id: string, next: Partial<T>) => void Object.assign(rows.find((row) => row.id === id) ?? {}, next);
  return {
    all,
    member: async (id) => all.members.find((member) => member.id === id) ?? null,
    loan: async (id) => all.loans.find((loan) => loan.id === id) ?? null,
    openLoan: async (bookId) => all.loans.find((loan) => loan.bookId === bookId && loan.returnedAt == null) ?? null,
    overdueLoans: async (before, page = {}) => {
      const rows = all.loans.filter((loan) => loan.returnedAt == null && loan.dueAt < before).sort((a, b) => a.dueAt - b.dueAt);
      const start = page.after == null ? 0 : rows.findIndex((loan) => loan.id === page.after) + 1;
      return rows.slice(start, start + (page.limit ?? 100));
    },
    updateLoan: async (id, next) => change(all.loans, id, next),
    updateMember: async (id, next) => change(all.members, id, next),
    hold: async (id) => all.holds.find((hold) => hold.id === id) ?? null,
    holds: async (bookId) => all.holds.filter((hold) => hold.bookId === bookId).sort((a, b) => a.placedAt - b.placedAt),
    addHold: async (hold) => void all.holds.push(hold),
    updateHold: async (id, next) => change(all.holds, id, next),
    removeHold: async (id) => void all.holds.splice(0, all.holds.length, ...all.holds.filter((hold) => hold.id !== id)),
    expiredHolds: async (now) => all.holds.filter((hold) => hold.readyUntil != null && hold.readyUntil < now),
  };
}

export function fakeEmail(): Email & { sent: string[] } {
  const sent: string[] = [];
  return { sent, send: async (to) => void sent.push(to) };
}

export const quiet: Log = { note: async () => {} };
