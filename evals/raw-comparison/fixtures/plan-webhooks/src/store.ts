export class ConflictError extends Error {}

export type Found = { value: unknown; version: number };
export type Write = { key: string; value: unknown; version: number };

/** The production store works the same way. */
export interface Store {
  /** Undefined when the key has never been written. */
  get(key: string): Promise<Found | undefined>;
  /**
   * Writes everything or nothing. `version` is the version you read, or 0 for a new key.
   * Throws ConflictError when any key has changed since. Other errors mean the store is down.
   */
  commit(writes: Write[]): Promise<void>;
}

export class MemoryStore implements Store {
  #rows = new Map<string, Found>();

  async get(key: string): Promise<Found | undefined> {
    await new Promise((done) => setImmediate(done));
    return structuredClone(this.#rows.get(key));
  }

  async commit(writes: Write[]): Promise<void> {
    await new Promise((done) => setImmediate(done));
    for (const write of writes) {
      if ((this.#rows.get(write.key)?.version ?? 0) !== write.version) throw new ConflictError(write.key);
    }
    for (const write of writes) {
      this.#rows.set(write.key, { value: structuredClone(write.value), version: write.version + 1 });
    }
  }
}
