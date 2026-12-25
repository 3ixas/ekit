export type Subscription = { id: string; plan: "monthly" | "yearly"; startedOn: string };
export type Charge = { on: string; pence: number };
export type Notice =
  | { kind: "reminder"; on: string; chargeOn: string; pence: number; previousPence?: number }
  | { kind: "cooling-off"; on: string; endsOn: string };

export const prices = { monthly: 800, yearly: 7200 };
const TRIAL_DAYS = 14;
const COOLING_OFF_DAYS = 14;

export const addDays = (date: string, days: number) => new Date(Date.parse(date) + days * 86_400_000).toISOString().slice(0, 10);

/** The same date some months later, or the last day of a shorter month. */
export function addMonths(date: string, months: number): string {
  const from = new Date(date);
  const lastDay = new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + months + 1, 0)).getUTCDate();
  return new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + months, Math.min(from.getUTCDate(), lastDay))).toISOString().slice(0, 10);
}

/** Every charge up to and including `until`, oldest first. */
export function chargesFor(one: Subscription, until: string): Charge[] {
  const first = one.plan === "yearly" ? addDays(one.startedOn, TRIAL_DAYS) : one.startedOn;
  const step = one.plan === "yearly" ? 12 : 1;
  const charges: Charge[] = [];
  for (let count = 0; addMonths(first, count * step) <= until; count += 1) {
    charges.push({ on: addMonths(first, count * step), pence: prices[one.plan] });
  }
  return charges;
}

/** Every email about a charge up to and including `until`, apart from receipts, oldest first. */
export function noticesFor(one: Subscription, until: string): Notice[] {
  const notices: Notice[] = [];
  chargesFor(one, until).forEach((charge, index, charges) => {
    const remind = (days: number) => notices.push({
      kind: "reminder", on: addDays(charge.on, -days), chargeOn: charge.on, pence: charge.pence,
      ...(index > 0 && { previousPence: charges[index - 1]!.pence }),
    });
    if (one.plan === "yearly") {
      if (index > 0) remind(30);
      remind(7);
      notices.push({ kind: "cooling-off", on: charge.on, endsOn: addDays(charge.on, COOLING_OFF_DAYS) });
    } else if (index > 0 && index % 6 === 0) {
      remind(7);
    }
  });
  return notices.sort((a, b) => a.on.localeCompare(b.on));
}

export function signUpText(plan: Subscription["plan"]): string {
  return plan === "yearly"
    ? "Free for 14 days, then £72 a year (£6 a month) until you cancel. We'll take the first £72 when the trial ends, and email you 7 days before. You can cancel online at any time. You have 14 days to change your mind after you sign up, and 14 more after each yearly payment."
    : "£8 a month until you cancel. We'll take £8 today and on this date each month, and email you a reminder about every six months, 7 days before a payment. You can cancel online at any time. You have 14 days to change your mind after you sign up.";
}
