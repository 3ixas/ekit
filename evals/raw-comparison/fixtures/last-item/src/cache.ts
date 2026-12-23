const values = new Map<string, number>();

/** Returns the cached value, or loads and keeps it. */
export async function cached(key: string, load: () => Promise<number>): Promise<number> {
  const hit = values.get(key);
  if (hit) return hit;
  const value = await load();
  values.set(key, value);
  return value;
}

export function forget(key: string): void {
  values.delete(key);
}
