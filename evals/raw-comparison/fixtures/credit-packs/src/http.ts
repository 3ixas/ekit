export interface Request {
  method: string;
  /** With the query string. */
  path: string;
  /** Names in lower case. */
  headers: Record<string, string | undefined>;
  /** Exactly as it arrived. */
  body?: string;
}

export interface Reply {
  status: number;
  body: unknown;
}

/** An answer that isn't a success. `message` is shown to the member. */
export class Failure extends Error {
  constructor(readonly status: number, readonly code: string, message: string) {
    super(message);
  }
}

export const notFound = () => new Failure(404, "not_found", "We couldn't find that.");
export const invalid = (message: string) => new Failure(400, "invalid", message);

const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;

export function readId(value: string): string {
  if (!UUID.test(value)) throw invalid("That link doesn't look right.");
  return value;
}

export function readBody(request: Request): Record<string, unknown> {
  let body: unknown;
  try {
    body = JSON.parse(request.body ?? "");
  } catch {
    throw invalid("We couldn't read that request.");
  }
  if (typeof body !== "object" || body === null || Array.isArray(body)) throw invalid("We couldn't read that request.");
  return body as Record<string, unknown>;
}
