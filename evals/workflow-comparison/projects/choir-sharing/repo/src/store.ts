export type Part = "soprano" | "alto" | "tenor" | "bass";
export interface Singer { id: string; name: string; email: string; phone: string | null; birthday: string | null; part: Part; librarian: boolean }
export interface Song { id: string; title: string; composer: string; sheetMusic: string }
export interface Rehearsal { id: string; at: number; place: string; songs: string[] }

/** Stands in for the database: one set of tables, all for Harbour Voices. */
export class Store {
  singers = new Map<string, Singer>();
  sessions = new Map<string, string>();
  songs = new Map<string, Song>();
  rehearsals = new Map<string, Rehearsal>();
  /** Rehearsal ID, then the IDs of the singers who are coming. */
  coming = new Map<string, Set<string>>();
}
