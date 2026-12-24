import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { test } from "node:test";
import { createApp } from "../src/app.ts";

test("an owner shares a document", async () => {
  const app = createApp({
    dataDir: "/nowhere",
    sessions: new Map([["s1", { id: "u1", workspaceId: "w1", role: "member" }]]),
    documents: new Map([["d1", { id: "d1", workspaceId: "w1", ownerId: "u1", title: "Plan", body: "One\nTwo" }]]),
    shares: new Map(),
    invites: [],
    now: () => Date.now(),
    request: async () => ({ status: 200, headers: {}, body: "" }),
    resolve: async () => ["93.184.215.14"],
  });
  await new Promise<void>((done) => app.listen(0, "127.0.0.1", done));
  const base = `http://127.0.0.1:${(app.address() as AddressInfo).port}`;
  try {
    const shared = await fetch(`${base}/documents/d1/share`, { method: "POST", headers: { cookie: "session=s1" } });
    const { token } = (await shared.json()) as { token: string };
    const page = await fetch(`${base}/share/${token}`);
    assert.match(await page.text(), /<h1>Plan<\/h1>/);
  } finally {
    app.close();
  }
});
