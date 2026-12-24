export type Row = { id: string; subtotalPence: number; discountPence: number };

export function toResponse(row: Row) {
  return { id: row.id, subtotal: row.subtotalPence, discountPence: row.discountPence, total: row.subtotalPence - row.discountPence };
}
