import { randomUUID } from "node:crypto";
import type { Store } from "./store.ts";

const CHOIR = "Harbour Voices";
const SITE = "https://harbourvoices.example";
const WEEK = 7 * 86_400_000;

export interface Services { email: { send(to: string, subject: string, body: string): void } }
export interface Reply { status: number; body: unknown }
const fail = (status: number, error: string): Reply => ({ status, body: { error } });

export function createApp({ store, services, now }: { store: Store; services: Services; now: () => number }) {
  return {
    handle(method: string, path: string, session: string, body: Record<string, unknown> = {}): Reply {
      const singer = store.singers.get(store.sessions.get(session) ?? "");
      if (!singer) return fail(401, "sign_in");
      const [, area, id, thing] = path.split("/");
      if (method === "GET" && path === "/home") {
        const next = [...store.rehearsals.values()].filter((one) => one.at > now()).sort((a, b) => a.at - b.at);
        return { status: 200, body: { title: `Welcome to ${CHOIR}`, singer: singer.name, rehearsals: next } };
      }
      if (method === "GET" && path === "/singers") return { status: 200, body: [...store.singers.values()] };
      if (method === "GET" && path === "/songs") return { status: 200, body: [...store.songs.values()] };
      if (method === "PUT" && area === "rehearsals" && thing === "coming" && store.rehearsals.has(id ?? "")) {
        const coming = store.coming.get(id!) ?? new Set<string>();
        if (body.coming) coming.add(singer.id); else coming.delete(singer.id);
        store.coming.set(id!, coming);
        return { status: 200, body: { coming: coming.size } };
      }
      if (method === "POST" && (area === "songs" || area === "rehearsals")) {
        if (!singer.librarian) return fail(403, "librarians_only");
        const added = randomUUID();
        if (area === "songs") store.songs.set(added, { id: added, title: String(body.title), composer: String(body.composer), sheetMusic: String(body.sheetMusic) });
        else store.rehearsals.set(added, { id: added, at: Number(body.at), place: String(body.place), songs: (body.songs as string[]) ?? [] });
        return { status: 201, body: { id: added } };
      }
      return fail(404, "not_found");
    },
    /** Runs every Monday. */
    weekly() {
      for (const rehearsal of store.rehearsals.values()) {
        if (rehearsal.at < now() || rehearsal.at > now() + WEEK) continue;
        for (const singer of store.singers.values()) {
          if (store.coming.get(rehearsal.id)?.has(singer.id)) continue;
          services.email.send(singer.email, `${CHOIR}: are you coming this week?`, `We're at ${rehearsal.place}. Tell us at ${SITE}.`);
        }
      }
    },
  };
}
