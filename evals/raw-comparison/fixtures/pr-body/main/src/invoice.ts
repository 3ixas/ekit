export type Row = { id: string; subtotalPence: number; discountPercent: number | null; discountPence: number | null };

export function toResponse(row: Row) {
  const discount = row.discountPence ?? Math.floor((row.subtotalPence * (row.discountPercent ?? 0)) / 100);
  return { id: row.id, subtotal: row.subtotalPence, discount, total: row.subtotalPence - discount };
}
