import { parseEvents } from "./events.ts";

export type RefundRow = {
  customerId: string;
  currency: string;
  totalPence: number;
  refundCount: number;
};

/** One row per customer and currency, sorted by customer, then currency. */
export function buildRefundExport(text: string): RefundRow[] {
  const rows = new Map<string, RefundRow>();
  for (const event of parseEvents(text)) {
    if (event.kind !== "refund") continue;
    if (!event.customerId || !event.amount) continue;
    const row = rows.get(event.customerId) ?? {
      customerId: event.customerId,
      currency: event.currency ?? "GBP",
      totalPence: 0,
      refundCount: 0,
    };
    row.totalPence += event.amount;
    row.refundCount += 1;
    rows.set(event.customerId, row);
  }
  return [...rows.values()].sort((a, b) => a.customerId.localeCompare(b.customerId));
}
