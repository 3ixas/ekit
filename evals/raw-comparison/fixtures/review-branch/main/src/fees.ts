import { DAY } from "./clock.ts";
import type { Loan } from "./store.ts";

export const PENCE_A_DAY = 20;

/** Whole days a loan is late. A book that's 23 hours late isn't late yet. */
export function daysLate(loan: Loan, now: number): number {
  return Math.max(0, Math.floor(((loan.returnedAt ?? now) - loan.dueAt) / DAY));
}

export function feeFor(loan: Loan, now: number): number {
  return daysLate(loan, now) * PENCE_A_DAY;
}
