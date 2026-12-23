/** Stands in for the real database. Each call is one round trip. */
export interface Db {
  readStock(sku: string): Promise<number>;
  /** Overwrites the count. */
  writeStock(sku: string, count: number): Promise<void>;
  /** In one step, adds `change` to the count unless that would take it below zero. Resolves to the new count, or null if refused. */
  changeStock(sku: string, change: number): Promise<number | null>;
  /** Saves a reservation. Resolves to false if the order already has one for this sku, whatever its state. */
  addReservation(orderId: string, sku: string, qty: number): Promise<boolean>;
  readReservation(orderId: string, sku: string): Promise<{ qty: number; cancelled: boolean } | null>;
  /** Marks a reservation cancelled. Resolves to its quantity, or null if there is none or it was already cancelled. */
  cancelReservation(orderId: string, sku: string): Promise<number | null>;
}
