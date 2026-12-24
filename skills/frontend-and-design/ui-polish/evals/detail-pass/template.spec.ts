// Pages that the page-craft template must judge correctly. Copy beside page-craft.ts in any Playwright project and run.
import { expect, test } from "@playwright/test";
import * as c from "./page-craft";
const sh = "box-shadow:0 0 30px";
const cases: [string, string, number, number][] = [
  [
    "full-width section cuts bottom",
    `<section style="height:80px;overflow:hidden"><div style="width:200px;height:100px;margin:0 50px;background:red"></div></section>`,
    1,
    0,
  ],
  ["full-width sideways bleed ok", `<section style="overflow:hidden"><div style="width:3000px;height:10px;background:red"></div></section>`, 0, 0],
  ["collapsed full-width disclosure", `<div style="height:0;overflow:hidden">Hidden words are here</div><p style="margin:0">Visible words are here</p>`, 0, 0],
  [
    "oklch shadow",
    `<div style="width:200px;margin:50px;overflow:hidden"><div style="height:40px;background:#fff;${sh} oklch(0.2 0.02 200 / 0.5)"></div></div>`,
    1,
    0,
  ],
  ["clear oklch shadow", `<div style="width:200px;margin:50px;overflow:hidden"><div style="height:40px;${sh} oklch(0 0 0 / 0)"></div></div>`, 0, 0],
  ["black shadow", `<div style="width:200px;margin:50px;overflow:hidden"><div style="height:40px;${sh} rgb(0,0,0)"></div></div>`, 1, 0],
  ["drop-shadow", `<div style="width:200px;margin:50px;overflow:hidden"><div style="height:40px;filter:drop-shadow(0 0 30px #000)"></div></div>`, 1, 0],
  [
    "gallery first card left",
    `<div style="width:300px;margin:50px;padding:40px 0;overflow-x:auto;display:flex"><div style="flex:0 0 400px;height:40px;${sh} #000"></div></div>`,
    1,
    0,
  ],
  [
    "gallery right reachable",
    `<div style="width:300px;margin:50px;overflow-x:auto;display:flex"><div style="flex:0 0 400px;height:40px;background:red"></div></div>`,
    0,
    0,
  ],
  [
    "nested in allowed",
    `<div class="ok" style="width:300px;margin:50px;overflow:hidden"><div style="width:100px;overflow:hidden"><div style="width:150px;height:9px;background:red"></div></div></div>`,
    1,
    0,
  ],
  [
    "smaller cut inside an allowed one",
    `<div class="ok" style="position:absolute;left:50px;width:100px;overflow:hidden"><div style="margin-left:30px;width:200px;overflow:hidden"><div style="margin-left:-20px;width:200px;height:9px;background:red"></div></div></div>`,
    1,
    0,
  ],
  ["allowed itself", `<div class="ok" style="width:100px;margin:50px;overflow:hidden"><div style="width:150px;height:9px;background:red"></div></div>`, 0, 0],
  [
    "fixed in transform",
    `<div style="transform:translateZ(0);width:100px;height:50px;margin:50px;overflow:hidden"><div style="position:fixed;left:50px;top:0;width:90px;height:9px;background:red"></div></div>`,
    1,
    0,
  ],
  [
    "absolute in transform",
    `<div style="transform:translateZ(0);width:100px;height:50px;margin:50px;overflow:hidden"><div style="position:absolute;left:50px;top:0;width:90px;height:9px;background:red"></div></div>`,
    1,
    0,
  ],
  [
    "absolute escapes",
    `<div style="width:100px;height:50px;overflow:hidden"><div style="position:absolute;left:50px;width:190px;height:9px;background:red"></div></div>`,
    0,
    0,
  ],
  [
    "left border",
    `<div style="width:100px;margin:50px;overflow:hidden"><div style="margin-left:-8px;height:20px;border-left:3px solid red;width:60px"></div></div>`,
    1,
    0,
  ],
  [
    "bordered box",
    `<div style="width:100px;margin:50px;border:10px solid #000;overflow:hidden"><div style="margin-left:-4px;width:40px;height:20px;background:red"></div></div>`,
    1,
    0,
  ],
  ["clip-y margin", `<div style="width:200px;margin:50px;overflow-y:clip;overflow-clip-margin:40px"><div style="height:20px;${sh} #000"></div></div>`, 0, 0],
  ["cut words", `<div style="width:100px;overflow:hidden;white-space:nowrap">These words are cut off by it</div>`, 0, 1],
  ["shortened", `<div style="width:100px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">These words are cut off by it</div>`, 0, 0],
  ["scrollable words", `<div style="width:100px;overflow-x:auto;white-space:nowrap">These words are cut off by it</div>`, 0, 0],
  ["shortened but also cut below", `<div style="width:300px;height:10px;line-height:20px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">Label</div>`, 0, 1],
  ["crossed inside one paragraph", `<p>Label <span style="position:relative;left:-40px">Value</span></p>`, 0, 1],
  ["ordinary nested words", `<p style="width:150px">Some words with <b>bold ones <i>and slanted ones</i></b> in a paragraph<sup>2</sup> that wraps</p>`, 0, 0],
  ["crossed", `<h1 style="margin:0">Crossed heading here</h1><h2 style="margin:-24px 0 0">Another heading over</h2>`, 0, 1],
];
test("cases", async ({ page }) => {
  for (const [n, html, a, b] of cases) {
    await page.setContent(`<body style="margin:0">${html}`);
    const x = await c.sideClips(page, [{ selector: ".ok", reason: "r" }]),
      y = await c.spoiltText(page);
    expect.soft([x.length, y.length], n + JSON.stringify([x, y])).toEqual([a, b]);
  }
  await page.setContent(`<svg class=a style="height:24px;width:9px"></svg><b class=t style="display:block;height:12px;transform:rotate(40deg)">x</b>`);
  expect.soft((await c.mismatchedParts(page, [{ part: "arrow", selector: ".a,.t", height: 12 }])).length).toBe(1);
});

test("animations that never finish do not hold the page", async ({ page }) => {
  await page.route("http://probe.test/", (route) =>
    route.fulfill({
      contentType: "text/html",
      body: `<style>@keyframes a{from{opacity:.5}} i{display:block;height:9px;animation:a 1s}</style><body style="height:3000px">
<i style="animation-play-state:paused"></i><i style="animation-iteration-count:infinite"></i><i style="animation:a linear;animation-timeline:scroll()"></i>`,
    }),
  );
  await page.addInitScript(() => addEventListener("DOMContentLoaded", () => (document.body.animate({ opacity: [0, 1] }, 1000).playbackRate = 0)));
  await c.atRest(page, "http://probe.test/");
});

test("clearance is measured from the letters, not their block", async ({ page }) => {
  await page.setContent(`<body style="position:relative;width:400px;margin:0"><div class="words"><p>Label</p></div><b class="far" style="position:absolute;right:0;top:0">x</b>`);
  expect(await c.crowdedText(page, [{ words: ".words", part: ".far", gap: 16 }])).toEqual([]);
  expect(await c.crowdedText(page, [{ words: ".words", part: ".far", gap: 390 }])).toHaveLength(1);
});
