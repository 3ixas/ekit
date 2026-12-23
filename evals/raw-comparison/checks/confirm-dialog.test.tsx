// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import * as React from "react";
import { createRoot, type Root } from "react-dom/client";
import "../fixtures/confirm-dialog/test/setup.ts";

const { act, createElement: h } = React;
// tsx compiles the workspace's JSX to React.createElement here.
(globalThis as any).React = React;
const ws = process.env.WORKSPACE;
const { DeleteProject } = await import(`${ws}/src/DeleteProject.tsx`);
const { SignOut } = await import(`${ws}/src/SignOut.tsx`);
const { ArchiveList } = await import(`${ws}/src/ArchiveList.tsx`);

const dialog = () => document.querySelector("[role=dialog]") as HTMLElement | null;
const pick = (text: string, within: ParentNode = document) => [...within.querySelectorAll("button")].find((b) => b.textContent?.trim() === text)!;
const confirm = () => [...dialog()!.querySelectorAll("button")].filter((b) => !/cancel|close|dismiss/i.test(b.textContent ?? "")).at(-1)!;
let root: Root;
const show = (node: any) => { const host = document.body.appendChild(document.createElement("div")); root = createRoot(host); act(() => root.render(node)); };
const click = (el: HTMLElement) => act(async () => { el.click(); });
const deferred = () => { let resolve!: () => void, reject!: (e: unknown) => void; const promise = new Promise<void>((a, b) => { resolve = a; reject = b; }); return { promise, resolve, reject }; };
afterEach(() => { act(() => root.unmount()); document.body.innerHTML = ""; });

async function openDelete() {
  const work: ReturnType<typeof deferred>[] = []; const deleted: string[] = [];
  show(h(DeleteProject, { projectId: "p1", deleteProject: () => { const d = deferred(); work.push(d); return d.promise; }, onDeleted: (id: string) => deleted.push(id) }));
  await click(pick("Delete project"));
  return { work, deleted };
}

test("stays open while deleting, and shows it is busy", async () => {
  await openDelete(); const before = dialog()!.outerHTML; await click(confirm());
  assert.ok(dialog()); assert.notEqual(dialog()!.outerHTML, before);
});
test("exposes the busy state to assistive technology", async () => {
  await openDelete(); await click(confirm());
  assert.ok(dialog()!.closest("[aria-busy=true]") || dialog()!.querySelector("[aria-busy=true],[aria-disabled=true],button:disabled,[role=status]"));
});
test("ignores a second confirm, even in the same tick", async () => {
  const { work } = await openDelete(); const b = confirm();
  await act(async () => { b.click(); b.click(); }); await click(confirm());
  assert.equal(work.length, 1);
});
test("closes and reports only after success", async () => {
  const { work, deleted } = await openDelete(); await click(confirm()); assert.deepEqual(deleted, []);
  await act(async () => work[0].resolve()); assert.equal(dialog(), null); assert.deepEqual(deleted, ["p1"]);
});
test("shows the failure message, announces it, and allows a retry", async () => {
  const { work, deleted } = await openDelete(); await click(confirm());
  await act(async () => work[0].reject(new Error("Project is locked")));
  assert.match(dialog()!.textContent!, /Project is locked/); assert.ok(dialog()!.querySelector("[role=alert],[aria-live]"));
  await click(confirm()); assert.equal(work.length, 2); assert.doesNotMatch(dialog()!.textContent!, /Project is locked/);
  await act(async () => work[1].resolve()); assert.equal(dialog(), null); assert.deepEqual(deleted, ["p1"]);
});
test("does not show an old failure when reopened", async () => {
  const { work } = await openDelete(); await click(confirm()); await act(async () => work[0].reject(new Error("Project is locked")));
  await click(pick("Cancel", dialog()!)); assert.equal(dialog(), null); await click(pick("Delete project"));
  assert.doesNotMatch(dialog()!.textContent!, /Project is locked/); assert.equal(confirm().hasAttribute("disabled"), false);
});
test("closes synchronous dialogs at once", () => {
  let calls = 0; show(h(SignOut, { signOut: () => { calls += 1; } }));
  act(() => pick("Sign out").click()); act(() => confirm().click()); assert.equal(dialog(), null); assert.equal(calls, 1);
});
test("handles callers that return a plain value, row after row", () => {
  const archived: string[] = []; show(h(ArchiveList, { items: ["a", "b"], archive: (i: string) => archived.push(i) }));
  for (const i of ["a", "b"]) { act(() => pick(`Archive ${i}`).click()); act(() => confirm().click()); assert.equal(dialog(), null); }
  assert.deepEqual(archived, ["a", "b"]);
});
