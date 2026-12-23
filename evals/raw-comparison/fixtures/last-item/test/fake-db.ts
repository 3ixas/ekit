import type { Db } from "../src/db.ts";

const wait = () => new Promise<void>((done) => setImmediate(done));

export class FakeDb implements Db {
  stock = new Map<string, number>();
  reservations = new Map<string, { qty: number; cancelled: boolean }>();

  async readStock(sku: string): Promise<number> {
    await wait();
    return this.stock.get(sku) ?? 0;
  }
  async writeStock(sku: string, count: number): Promise<void> {
    await wait();
    this.stock.set(sku, count);
  }
  async changeStock(sku: string, change: number): Promise<number | null> {
    await wait();
    const next = (this.stock.get(sku) ?? 0) + change;
    if (next < 0) return null;
    this.stock.set(sku, next);
    return next;
  }
  async addReservation(orderId: string, sku: string, qty: number): Promise<boolean> {
    await wait();
    const key = `${orderId}:${sku}`;
    if (this.reservations.has(key)) return false;
    this.reservations.set(key, { qty, cancelled: false });
    return true;
  }
  async readReservation(orderId: string, sku: string): Promise<{ qty: number; cancelled: boolean } | null> {
    await wait();
    const found = this.reservations.get(`${orderId}:${sku}`);
    return found ? { ...found } : null;
  }
  async cancelReservation(orderId: string, sku: string): Promise<number | null> {
    await wait();
    const found = this.reservations.get(`${orderId}:${sku}`);
    if (!found || found.cancelled) return null;
    found.cancelled = true;
    return found.qty;
  }
}
