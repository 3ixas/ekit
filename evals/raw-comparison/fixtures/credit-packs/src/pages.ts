export const PAGE = 50;

/** Splits off the extra row that shows there's another page. */
export function page<Row>(rows: Row[], cursor: (row: Row) => string): { rows: Row[]; next: string | null } {
  const shown = rows.slice(0, PAGE);
  return { rows: shown, next: rows.length > PAGE ? cursor(shown.at(-1)!) : null };
}
