import { refund } from "./services";
import { save } from "./store";
import type { Subscription } from "./plans";

const reasons = ["too expensive", "not enough spots", "stopped kitesurfing", "other"];

/** POST /account/cancel, from the button on the account page. */
export async function cancel(one: Subscription, form: { reason?: string }, today: string) {
  if (!form.reason || !reasons.includes(form.reason)) {
    return { status: 400, message: "Tell us why you're leaving so we can finish cancelling." };
  }
  await save({ ...one, cancelledOn: today });
  return { status: 200, message: `You can use Kiteline until ${one.renewsOn}.` };
}

/** Support runs this when someone cancels in a cooling-off period. The refund goes back to the same card. */
export async function coolingOffRefund(one: Subscription, pence: number) {
  await refund(one, pence, { withinDays: 30, idempotencyKey: `${one.id}:cooling-off` });
}
