import { addDays, isMonday, monthsBetween, sameDay } from "./dates";
import { charge, email, push } from "./services";
import { plans, type Subscription } from "./plans";

/** Runs at 07:00 every day. */
export async function daily(today: string, subscriptions: Subscription[]) {
  for (const one of subscriptions) {
    if (one.cancelledOn) continue;

    if (one.onTrial && sameDay(today, addDays(one.renewsOn, -2))) {
      await push(one.id, "Your trial ends in 2 days. Enjoying Kiteline?");
    }

    if (one.plan === "yearly" && !one.onTrial && sameDay(today, addDays(one.renewsOn, -10))) {
      await email(one.email, "yearly-reminder", { on: one.renewsOn, pence: plans.yearly.pence });
    }

    // Every sixth monthly payment
    if (one.plan === "monthly" && monthsBetween(one.startedOn, one.renewsOn) % 6 === 0 && sameDay(today, addDays(one.renewsOn, -7))) {
      await email(one.email, "monthly-reminder", { on: one.renewsOn, pence: plans.monthly.pence });
    }

    // Three days early, so a failed card can be retried before the new period starts
    if (sameDay(today, addDays(one.renewsOn, -3)) && !one.onTrial) {
      await charge(one, { idempotencyKey: `${one.id}:${one.renewsOn}` });
    }

    if (one.onTrial && sameDay(today, one.renewsOn)) {
      await charge(one, { idempotencyKey: `${one.id}:${one.renewsOn}` });
      await email(one.email, "welcome-to-paid", { pence: plans[one.plan].pence });
    }
  }

  if (isMonday(today)) {
    const since = addDays(today, -7);
    for (const one of subscriptions.filter((item) => item.cancelledOn && item.cancelledOn >= since)) {
      await email(one.email, "cancelled", { endsOn: one.renewsOn });
    }
  }
}
