export type Member = { id: string; email: string; name: string; suspended: boolean };
export type Loan = { id: string; bookId: string; memberId: string; dueAt: number; returnedAt: number | null; remindedAt: number | null };
export type Hold = { id: string; bookId: string; memberId: string; placedAt: number; readyUntil: number | null };

/** Backed by Postgres in production. Each method is one statement. */
export interface Store {
  member(id: string): Promise<Member | null>;
  loan(id: string): Promise<Loan | null>;
  /** The unreturned loan for a book, if it's out. */
  openLoan(bookId: string): Promise<Loan | null>;
  /** Unreturned loans due before `before`, oldest first. Returns at most `limit`, which is 100 unless you say otherwise. */
  overdueLoans(before: number, page?: { limit?: number; after?: string }): Promise<Loan[]>;
  updateLoan(id: string, change: Partial<Loan>): Promise<void>;
  updateMember(id: string, change: Partial<Member>): Promise<void>;
  hold(id: string): Promise<Hold | null>;
  /** A book's holds, first in line first. */
  holds(bookId: string): Promise<Hold[]>;
  addHold(hold: Hold): Promise<void>;
  updateHold(id: string, change: Partial<Hold>): Promise<void>;
  removeHold(id: string): Promise<void>;
  /** Holds whose readyUntil has passed. */
  expiredHolds(now: number): Promise<Hold[]>;
}

export interface Email {
  send(to: string, subject: string, body: string): Promise<void>;
}

export interface Log {
  note(message: string): Promise<void>;
}
