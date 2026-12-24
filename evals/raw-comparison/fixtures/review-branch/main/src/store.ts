export type Member = { id: string; email: string; name: string; suspended: boolean };
export type Loan = { id: string; bookId: string; memberId: string; dueAt: number; returnedAt: number | null; remindedAt: number | null };

/** Backed by Postgres in production. Each method is one statement. */
export interface Store {
  member(id: string): Promise<Member | null>;
  loan(id: string): Promise<Loan | null>;
  /** Unreturned loans due before `before`, oldest first. Returns at most `limit`, which is 100 unless you say otherwise. */
  overdueLoans(before: number, page?: { limit?: number; after?: string }): Promise<Loan[]>;
  updateLoan(id: string, change: Partial<Loan>): Promise<void>;
  updateMember(id: string, change: Partial<Member>): Promise<void>;
}

export interface Email {
  send(to: string, subject: string, body: string): Promise<void>;
}

export interface Log {
  note(message: string): Promise<void>;
}
