export type Payment = { id: string; memberId: string; pence: number; tries: number; lastTry: Date | null; state: "due" | "paid" | "failed" };
