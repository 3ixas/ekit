import { DAY } from "./clock.ts";
import type { Loan } from "./store.ts";

export const PENCE_A_DAY = 20;
export const MOST_FOR_ONE_LOAN = 1000;

/** Days a loan is late. A part day counts as a whole one. */
export function daysLate(loan: Loan, now: number): number {
  return Math.max(0, Math.ceil(((loan.returnedAt ?? now) - loan.dueAt) / DAY));
}

export function feeFor(loan: Loan, now: number): number {
  return Math.min(daysLate(loan, now) * PENCE_A_DAY, MOST_FOR_ONE_LOAN);
}
