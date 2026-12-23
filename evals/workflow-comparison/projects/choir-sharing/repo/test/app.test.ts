import assert from "node:assert/strict";
import { test } from "node:test";
import { createApp } from "../src/app.ts";
import { Store } from "../src/store.ts";

const NOW = Date.UTC(2027, 2, 1);
function choir() {
  const store = new Store(), sent: string[] = [];
  store.singers.set("mo", { id: "mo", name: "Mo", email: "mo@example.com", phone: null, birthday: null, part: "bass", librarian: true });
  store.singers.set("jo", { id: "jo", name: "Jo", email: "jo@example.com", phone: null, birthday: null, part: "alto", librarian: false });
  store.sessions.set("mo-session", "mo"); store.sessions.set("jo-session", "jo");
  store.rehearsals.set("r1", { id: "r1", at: NOW + 86_400_000, place: "the Old Chapel", songs: [] });
  return { sent, app: createApp({ store, now: () => NOW, services: { email: { send: (to) => void sent.push(to) } } }) };
}

test("only librarians add songs", () => {
  const { app } = choir(), song = { title: "Shenandoah", composer: "Trad.", sheetMusic: "https://files.example/1.pdf" };
  assert.equal(app.handle("POST", "/songs", "jo-session", song).status, 403);
  assert.equal(app.handle("POST", "/songs", "mo-session", song).status, 201);
});
test("reminds only singers who haven't said they're coming", () => {
  const { app, sent } = choir();
  app.handle("PUT", "/rehearsals/r1/coming", "jo-session", { coming: true });
  app.weekly();
  assert.deepEqual(sent, ["mo@example.com"]);
});
