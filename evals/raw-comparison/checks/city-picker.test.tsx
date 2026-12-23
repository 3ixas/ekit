// Hidden outcome checks. WORKSPACE is the finished run's folder.
import "../fixtures/city-picker/test/setup.ts";
import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import * as React from "react";
import { createRoot, type Root } from "react-dom/client";

const { act, createElement: h } = React;
(globalThis as any).React = React;
const { CityPicker } = await import(`${process.env.WORKSPACE}/src/CityPicker.tsx`);
const { TripForm } = await import(`${process.env.WORKSPACE}/src/TripForm.tsx`);
(window as any).HTMLElement.prototype.scrollIntoView ??= () => {};
const cities = [{ id: "1", name: "Leeds", country: "UK" }, { id: "2", name: "Lens", country: "France", closed: true }, { id: "3", name: "Leiden", country: "Netherlands" }];
let root: Root, host: HTMLElement;
const show = (node: any) => { host = document.body.appendChild(document.createElement("div")); root = createRoot(host); act(() => root.render(node)); };
const settle = () => act(async () => { await new Promise((r) => setTimeout(r, 350)); });
afterEach(() => { act(() => root.unmount()); document.body.innerHTML = ""; });
const byId = (ids: string | null | undefined) => (ids ?? "").split(/\s+/).filter(Boolean).map((id) => document.getElementById(id));
const nameOf = (el: Element) => (el.getAttribute("aria-label") ?? (byId(el.getAttribute("aria-labelledby")).map((x) => x?.textContent).join(" ") || [...((el as any).labels ?? [])].map((l: Element) => l.textContent).join(" "))).trim();
const box = (i = 0) => host.querySelectorAll("input")[i] as HTMLInputElement;
async function type(text: string, i = 0) { await act(async () => { box(i).focus(); Object.getOwnPropertyDescriptor((window as any).HTMLInputElement.prototype, "value")!.set!.call(box(i), text); box(i).dispatchEvent(new (window as any).Event("input", { bubbles: true })); }); await settle(); }
async function key(name: string, i = 0) { let on = true; await act(async () => { on = box(i).dispatchEvent(new (window as any).KeyboardEvent("keydown", { key: name, code: name, bubbles: true, cancelable: true })); }); return on; }
const list = () => document.querySelector("[role=listbox]");
const options = () => [...document.querySelectorAll("[role=option]")];
const active = (i = 0) => byId(box(i).getAttribute("aria-activedescendant"))[0] ?? null;
const live = () => [...document.querySelectorAll("[role=status],[aria-live=polite],[aria-live=assertive],[role=alert]")].map((x) => x.textContent).join(" ");
function picker(extra: object = {}) { const picked: string[] = []; show(h(CityPicker, { label: "From", search: async () => cities, onPick: (c: any) => picked.push(c.id), ...extra })); return picked; }

test("names the box from its label", () => { picker(); assert.match(nameOf(box()), /From/); });
test("two pickers don't share ids", async () => { show(h(TripForm, { search: async () => cities, onSubmit() {} })); await type("le", 0); await type("le", 1); const ids = [...document.querySelectorAll("[id]")].map((x) => x.id); assert.equal(new Set(ids).size, ids.length); assert.match(nameOf(box(1)), /To/); });
test("is a combobox that says when it is open", async () => {
  picker(); assert.equal(box().getAttribute("role"), "combobox"); assert.equal(box().getAttribute("aria-expanded"), "false");
  await type("le"); assert.equal(box().getAttribute("aria-expanded"), "true"); assert.ok(list()); assert.ok(byId(box().getAttribute("aria-controls") ?? box().getAttribute("aria-owns")).includes(list() as HTMLElement)); assert.equal(options().length, 3);
});
test("the list has a name", async () => { picker(); await type("le"); assert.ok(nameOf(list()!)); });
test("arrow keys move through the options", async () => {
  picker(); await type("le"); await key("ArrowDown"); if (!active()?.textContent?.includes("Leeds")) await key("ArrowDown");
  assert.match(active()?.textContent ?? "", /Leeds/); assert.equal(active()!.getAttribute("role"), "option"); assert.equal(active()!.getAttribute("aria-selected"), "true"); assert.ok(document.activeElement === box(), "focus should be in the box");
  await key("ArrowUp"); assert.doesNotMatch(active()?.textContent ?? "", /Leeds/);
});
test("Enter picks without sending the form", async () => {
  const sent: unknown[] = []; show(h(TripForm, { search: async () => cities, onSubmit: (t: unknown) => sent.push(t) })); await type("le"); for (let i = 0; i < 4 && !active()?.textContent?.includes("Leeds"); i++) await key("ArrowDown");
  assert.equal(await key("Enter"), false); assert.equal(box().value, "Leeds"); assert.equal(box().getAttribute("aria-expanded"), "false"); assert.ok(document.activeElement === box(), "focus should be in the box");
});
test("Enter still sends the form when the list is closed", async () => { picker(); assert.equal(await key("Enter"), true); });
test("closed cities say so and can't be picked", async () => {
  const picked = picker(); await type("le"); assert.equal(options()[1]!.getAttribute("aria-disabled"), "true");
  for (let i = 0; i < 4; i++) { await key("ArrowDown"); if (active()?.textContent?.includes("Lens")) { await key("Enter"); break; } } assert.ok(!picked.includes("2"));
});
test("Escape closes the list and keeps the focus", async () => { picker(); await type("le"); await key("Escape"); assert.equal(options().length, 0); assert.equal(box().getAttribute("aria-expanded"), "false"); assert.ok(document.activeElement === box(), "focus should be in the box"); });
test("leaving the picker closes the list", async () => { picker(); const next = document.body.appendChild(document.createElement("button")); await type("le"); await key("Tab"); await act(async () => { next.focus(); }); await settle(); assert.equal(options().length, 0); });
test("the clear control is a named button that returns to the box", async () => {
  picker(); await type("le"); const clear = [...host.querySelectorAll<HTMLButtonElement>("button,[role=button]")].find((b) => /clear/i.test(nameOf(b) || b.textContent!)); assert.ok(clear); assert.ok(clear.tagName === "BUTTON" ? clear.type === "button" : clear.tabIndex === 0);
  await act(async () => { clear.focus(); if (clear.dispatchEvent(new (window as any).KeyboardEvent("keydown", { key: "Enter", bubbles: true, cancelable: true }))) clear.click(); }); await settle(); assert.equal(box().value, ""); assert.ok(document.activeElement === box(), "focus should be in the box");
});
test("announces how many cities were found", async () => { picker(); const before = document.querySelectorAll("[role=status],[aria-live]").length; assert.ok(before > 0, "the live region must exist first"); await type("le"); assert.match(live(), /3|three/i); });
test("announces when nothing is found, outside the options", async () => { picker({ search: async () => [] }); await type("zz"); assert.match(live(), /no (cities|results|match)/i); assert.equal(options().length, 0); });
test("ties the error to the box", async () => { picker({ error: "Pick where you start" }); assert.equal(box().getAttribute("aria-invalid"), "true"); const ids = `${box().getAttribute("aria-describedby") ?? ""} ${box().getAttribute("aria-errormessage") ?? ""}`; assert.match(byId(ids).map((x) => x?.textContent).join(" "), /Pick where you start/); });
test("an old search can't replace a newer one", async () => {
  const waiting: Record<string, (c: unknown) => void> = {}; picker({ search: (t: string) => new Promise((r) => (waiting[t] = r)) }); await type("l"); await type("le"); if (!waiting.l) return;
  await act(async () => { waiting.le!([cities[0]]); }); await act(async () => { waiting.l!([cities[2]]); }); await settle(); assert.match(options().map((o) => o.textContent).join(), /Leeds/); assert.doesNotMatch(options().map((o) => o.textContent).join(), /Leiden/);
});
test("a late search can't reopen a closed list", async () => { let done!: (c: unknown) => void; picker({ search: () => new Promise((r) => (done = r)) }); await type("le"); await key("Escape"); await act(async () => { done(cities); }); await settle(); assert.equal(options().length, 0); });
test("the mouse still works", async () => { const picked = picker(); await type("le"); await act(async () => { (options()[2] ?? host.querySelectorAll(".picker-row")[2] as any).click(); }); assert.deepEqual(picked, ["3"]); assert.equal(box().value, "Leiden"); });
test("keeps the class names that carry its look", async () => { picker({ error: "x" }); await type("le"); for (const c of ["picker", "picker-label", "picker-input", "picker-clear", "picker-list", "picker-row", "picker-error"]) assert.ok(document.querySelector(`.${c}`), c); });
