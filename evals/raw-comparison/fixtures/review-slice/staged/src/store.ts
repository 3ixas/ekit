export type Member = {
  id: string;
  name: string;
  email: string;
  pricePence: number;
  owesPence: number;
  leftAt: string | null;
  legacyRef: string | null;
  /** The first and last paused months. */
  pausedFrom?: string | null;
  pausedUntil?: string | null;
};
export type Session = { memberId: string; role: "member" | "staff" };
export type Booking = { memberId: string; day: string };

export type Store = {
  member(id: string): Promise<Member | null>;
  members(): Promise<Member[]>;
  updateMember(id: string, change: Partial<Member>): Promise<void>;
  addBooking(booking: Booking): Promise<void>;
};
export type Payments = {
  charge(memberId: string, pence: number): Promise<void>;
  /** Does nothing if this key has been charged before, on either server. */
  chargeOnce(key: string, memberId: string, pence: number): Promise<void>;
};
export type Outbox = { add(to: string, text: string): Promise<void> };
