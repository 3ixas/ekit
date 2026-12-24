export interface Member { id: string; name: string; email: string; phone: string | null; organiser: boolean }
export interface Dinner { id: string; at: number; menu: string; seats: number; pencePerSeat: number }
export interface Booking { id: string; dinner: string; member: string; seats: 1 | 2; payment: string }

/** Stands in for the database. */
export class Store {
  members = new Map<string, Member>();
  sessions = new Map<string, string>();
  dinners = new Map<string, Dinner>();
  bookings = new Map<string, Booking>();
}
