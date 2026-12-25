export const plans = {
  yearly: { pence: 3600, cents: 4200, months: 12, trialDays: 7 },
  monthly: { pence: 500, cents: 600, months: 1, trialDays: 0 },
} as const;

export type Subscription = {
  id: string;
  email: string;
  country: "GB" | "IE";
  plan: keyof typeof plans;
  startedOn: string;
  /** The first day of the next period, which is when the next payment covers from. */
  renewsOn: string;
  onTrial: boolean;
  cancelledOn?: string;
};
