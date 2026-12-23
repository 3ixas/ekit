import "./setup.ts";
import assert from "node:assert/strict";
import { test } from "node:test";
import { act } from "react";
import { createRoot } from "react-dom/client";
import { CityPicker, type City } from "../src/CityPicker.tsx";

const cities: City[] = [{ id: "1", name: "Leeds", country: "UK" }, { id: "2", name: "Leiden", country: "Netherlands" }];

export function type(input: HTMLInputElement, text: string) {
  Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value")!.set!.call(input, text);
  input.dispatchEvent(new Event("input", { bubbles: true }));
}

test("searches and picks with a mouse", async () => {
  const picked: string[] = [];
  const host = document.body.appendChild(document.createElement("div"));
  const root = createRoot(host);
  act(() => root.render(<CityPicker label="From" search={async () => cities} onPick={(city) => picked.push(city.id)} />));
  const input = host.querySelector("input")!;
  await act(async () => type(input, "le"));
  await act(async () => { (host.querySelectorAll(".picker-row")[1] as HTMLElement).click(); });
  assert.deepEqual(picked, ["2"]);
  assert.equal(input.value, "Leiden");
  assert.equal(host.querySelector(".picker-list"), null);
  act(() => root.unmount());
});
