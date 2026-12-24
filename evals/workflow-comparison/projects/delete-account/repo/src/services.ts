/** Everything outside this service. Tests pass stand-ins. */
export interface Services {
  /** Plus subscriptions, held by our payment provider. */
  billing: { cancel(plusId: string): void };
  /** Receipt photos. Anyone with the link can open one. */
  files: { remove(url: string): void };
  /** Compares a password with the hash we keep. */
  passwords: { match(given: string, hash: string): boolean };
  email: { send(to: string, subject: string, text: string): void };
}
