export interface Person { id: string; name: string; email: string; passwordHash: string; bankDetails: string | null; plusId: string | null }
export interface Group { id: string; name: string; ownerId: string; people: string[] }
export interface Cost { id: string; groupId: string; title: string; amount: number; paidBy: string; sharedBy: string[]; receipt: string | null; at: number }
export interface RepeatingCost { id: string; groupId: string; title: string; amount: number; paidBy: string; sharedBy: string[]; dayOfMonth: number }
export interface Settlement { id: string; groupId: string; from: string; to: string; amount: number; at: number }
export interface Invite { id: string; groupId: string; from: string; email: string }
/** A Plus payment. Our accountant works from these. */
export interface Payment { id: string; personId: string; name: string; email: string; amount: number; at: number }

/** Keeps everything in memory. The real one saves the same fields to disk after each request. */
export class Store {
  people = new Map<string, Person>();
  sessions = new Map<string, { personId: string }>();
  groups = new Map<string, Group>();
  costs = new Map<string, Cost>();
  repeating = new Map<string, RepeatingCost>();
  settlements = new Map<string, Settlement>();
  invites = new Map<string, Invite>();
  payments = new Map<string, Payment>();
}
