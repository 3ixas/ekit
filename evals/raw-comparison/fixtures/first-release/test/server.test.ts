import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { test } from "node:test";
import { app } from "../src/server.ts";

test("books a visit", async () => {
  const server = app().listen(0);
  const { port } = server.address() as AddressInfo;
  const response = await fetch(`http://localhost:${port}/visit`, { method: "POST", body: new URLSearchParams({ name: "Ana", email: "ana@example.org", day: "2027-03-06" }) });
  assert.match(await response.text(), /See you on 2027-03-06/);
  server.close();
});
