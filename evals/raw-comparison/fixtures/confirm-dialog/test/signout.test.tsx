import "./setup.ts";
import assert from "node:assert/strict";
import { test } from "node:test";
import { act } from "react";
import { createRoot } from "react-dom/client";
import { SignOut } from "../src/SignOut.tsx";

const button = (name: string) => [...document.querySelectorAll("button")].find((b) => b.textContent === name)!;

test("signs out and closes", () => {
  let calls = 0;
  const host = document.body.appendChild(document.createElement("div"));
  const root = createRoot(host);
  act(() => root.render(<SignOut signOut={() => { calls += 1; }} />));
  act(() => button("Sign out").click());
  act(() => button("Confirm").click());
  assert.equal(calls, 1);
  assert.equal(document.querySelector("[role=dialog]"), null);
  act(() => root.unmount());
});
