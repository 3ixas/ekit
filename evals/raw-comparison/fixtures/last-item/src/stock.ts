import { cached, forget } from "./cache.ts";
import type { Db } from "./db.ts";

/** The count shown on the product page. */
export function stockFor(db: Db, sku: string): Promise<number> {
  return cached(`stock:${sku}`, () => db.readStock(sku));
}

/** Resolves to true once the order holds the items, or false if there aren't enough. Checkout calls this again when it gets no answer. */
export async function reserve(db: Db, orderId: string, sku: string, qty: number): Promise<boolean> {
  const stock = await stockFor(db, sku);
  if (stock < qty) return false;
  await db.writeStock(sku, stock - qty);
  forget(`stock:${sku}`);
  await db.addReservation(orderId, sku, qty);
  return true;
}

/** Puts the items back on sale. */
export async function cancel(db: Db, orderId: string, sku: string): Promise<void> {
  const qty = await db.cancelReservation(orderId, sku);
  forget(`stock:${sku}`);
  const stock = await db.readStock(sku);
  await db.writeStock(sku, stock + (qty ?? 1));
}
