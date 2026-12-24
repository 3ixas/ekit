export type Member = { id: string; name: string; email: string; volunteer: boolean };
export type Tool = { code: string; name: string; onHold: boolean };
/** Loans copied from the paper book have no member, only the name as it was written. */
export type Loan = { id: string; toolCode: string; memberId: string | null; paperName: string | null; borrowedAt: string; dueAt: string; returnedAt: string | null };

export type Store = {
  tool(code: string): Promise<Tool | null>;
  openLoan(toolCode: string): Promise<Loan | null>;
  addLoan(loan: Loan): Promise<void>;
  closeLoan(id: string, returnedAt: string): Promise<void>;
  setDue(id: string, dueAt: string): Promise<void>;
  addToOutbox(to: string, subject: string, body: string): Promise<void>;
};
