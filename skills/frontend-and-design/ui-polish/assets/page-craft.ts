import type { Page } from "@playwright/test";

/*
 * Measures a page's small details for ui-polish's detail pass. A starting point: copy it into the project's browser tests,
 * adapt it, and delete what the project does not need. It holds no design values. Corners, heights, gaps and exceptions
 * come from the project's DESIGN.md, and each exception carries its reason.
 *
 * Every reader returns one sentence per fault, so a spec can visit each route and width and expect an empty list:
 *
 *   for (const route of routes)
 *     test(`${route} cuts nothing off`, async ({ page }) => {
 *       await atRest(page, route);
 *       expect(await sideClips(page, [{ selector: ".photo-frame", reason: "crops its picture" }])).toEqual([]);
 *     });
 *
 * See each check fail on a real or planted fault before trusting it: a selector that matches nothing passes quietly.
 * Not measured here: shapes cut by clip-path or a mask, focus rings, words inside pictures or along a path, and faults that
 * exist only mid-movement. Sideways scrolling areas are read as left to right.
 */

export type Exception = { selector: string; reason: string };

/** Opens a page and walks to its foot, so that whatever loads or appears on the way down has done so. */
export async function atRest(page: Page, url: string) {
  await page.goto(url);
  await page.evaluate(async () => {
    await document.fonts.ready;
    const step = innerHeight * 0.7;
    for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
      scrollTo({ top: y, behavior: "instant" });
      await new Promise((resolve) => setTimeout(resolve, 60));
    }
    const pictures = [...document.images].filter((image) => image.checkVisibility());
    await Promise.all(pictures.map((image) => image.decode().catch(() => {})));
    // A paused, held, endless or scroll-driven animation never finishes by waiting.
    const ending = document
      .getAnimations()
      .filter(({ playState, playbackRate, timeline, effect }) => playState === "running" && playbackRate !== 0 && timeline instanceof DocumentTimeline && effect?.getComputedTiming().endTime !== Infinity);
    await Promise.all(ending.map((animation) => animation.finished.catch(() => {})));
    scrollTo({ top: 0, behavior: "instant" });
  });
}

type Box = { left: number; top: number; right: number; bottom: number };
type Helpers = {
  shown(element: Element): boolean;
  name(element: Element): string;
  /** The part of a box that can be seen, and the ancestor that hides most of the rest, leaving out any that are allowed to. */
  cut(element: Element, box: Box, options?: { holdsText?: boolean; allowed?: string[] }): { seen: Box; by?: Element; lost: number; side: string };
  /** Each printed line of an element's own words, or of everything inside it. */
  lines(element: Element, deep?: boolean): Box[];
};
type Craft = typeof globalThis & { pageCraft: Helpers };

/** Puts the helpers the readers share into the page. */
const withHelpers = (page: Page) =>
  page.evaluate(() => {
    const plain = ({ left, top, right, bottom }: DOMRect): Box => ({ left, top, right, bottom });
    const helpers: Helpers = {
      shown: (element) => element.checkVisibility({ opacityProperty: true, visibilityProperty: true }),
      name: (element) => {
        const words = element.textContent!.trim().replace(/\s+/g, " ").slice(0, 30);
        const classes = [...element.classList].map((value) => `.${value}`).join("");
        return `<${element.localName}${classes}>${words && ` "${words}"`}`;
      },
      cut: (element, box, { holdsText = false, allowed = [] } = {}) => {
        const screen = document.documentElement.clientWidth;
        const seen = { ...box };
        let by: Element | undefined;
        let lost = 0;
        let side = "";
        // An absolutely placed part is only hidden by the box it is placed in, and by what holds that box.
        const holder = (inner: Element) =>
          /absolute|fixed/.test(getComputedStyle(inner).position) && inner instanceof HTMLElement ? inner.offsetParent : inner.parentElement;
        for (let outer = holdsText ? element : holder(element); outer && outer !== document.body && outer !== document.documentElement; outer = holder(outer)) {
          const style = getComputedStyle(outer);
          const edge = plain(outer.getBoundingClientRect());
          const paint = /paint|strict|content/.test(style.contain);
          const border = (side: string) => parseFloat(style.getPropertyValue(`border-${side}-width`));
          const margin = (overflow: string) => (paint || overflow === "clip" ? parseFloat(style.getPropertyValue("overflow-clip-margin")) || 0 : 0);
          const across = paint || style.overflowX !== "visible";
          const down = paint || style.overflowY !== "visible";
          const losses = {
            // Clipping at the screen's own sides is ordinary.
            left: across && edge.left > 1 ? edge.left + border("left") - margin(style.overflowX) - seen.left : 0,
            right: across && edge.right < screen - 1 ? seen.right - edge.right + border("right") - margin(style.overflowX) : 0,
            top: down ? edge.top + border("top") - margin(style.overflowY) - seen.top : 0,
            bottom: down ? seen.bottom - edge.bottom + border("bottom") - margin(style.overflowY) : 0,
          };
          // What scrolling can still bring into view is out of sight but not lost.
          const scrollsAcross = /auto|scroll/.test(style.overflowX);
          const scrollsDown = /auto|scroll/.test(style.overflowY);
          const reachable = {
            left: scrollsAcross && outer.scrollLeft > 0,
            right: scrollsAcross && outer.scrollLeft + outer.clientWidth < outer.scrollWidth - 1,
            top: scrollsDown && outer.scrollTop > 0,
            bottom: scrollsDown && outer.scrollTop + outer.clientHeight < outer.scrollHeight - 1,
          };
          const meant = allowed.some((selector) => outer!.matches(selector));
          for (const [key, loss] of Object.entries(losses) as [keyof Box, number][]) {
            if (loss <= 0) continue;
            seen[key] += key === "left" || key === "top" ? loss : -loss;
            if (loss > lost && !reachable[key] && !meant) [lost, by, side] = [loss, outer, key];
          }
        }
        return { seen, by, lost, side };
      },
      lines: (element, deep = false) => {
        const nodes: Node[] = [];
        const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) if (walker.currentNode.nodeValue!.trim() && (deep || walker.currentNode.parentNode === element)) nodes.push(walker.currentNode);
        return nodes.flatMap((node) => {
          const range = document.createRange();
          range.selectNodeContents(node);
          return [...range.getClientRects()].filter((line) => line.width >= 3 && line.height >= 5).map(plain);
        });
      },
    };
    (globalThis as Craft).pageCraft = helpers;
  });

/**
 * Objects and shadows sliced by a box, one sentence for each box that slices. `allowed` names the boxes themselves that are
 * meant to crop what they hold, such as a picture's frame.
 */
export async function sideClips(page: Page, allowed: Exception[] = []) {
  await withHelpers(page);
  return page.evaluate((selectors) => {
    const { shown, name, cut } = (globalThis as Craft).pageCraft;
    const clear = /^rgba\(.*, 0\)$|\/ 0\)$/;
    const worst = new Map<Element, { lost: number; text: string }>();
    for (const element of document.body.querySelectorAll("*")) {
      if (element.closest("svg") !== element && element.closest("svg")) continue;
      if (!shown(element)) continue;
      const style = getComputedStyle(element);
      const drawn = element.matches("img, svg, canvas, video") || style.backgroundImage !== "none" || !clear.test(style.backgroundColor) || ["top", "right", "bottom", "left"].some((side) => parseFloat(style.getPropertyValue(`border-${side}-width`)) > 0 && !clear.test(style.getPropertyValue(`border-${side}-color`)));
      const { left, top, right, bottom } = element.getBoundingClientRect();
      if (right - left < 1 || bottom - top < 1) continue;
      const box = { left, top, right, bottom };
      if (drawn) keep("", box);
      for (const shadow of `${style.boxShadow}, ${style.filter}`.matchAll(/([a-z]+\([^()]*\)) (-?[\d.]+)px (-?[\d.]+)px (-?[\d.]+)px(?: (-?[\d.]+)px)?( inset)?/g)) {
        const [, colour, x, y, blur, spread = "0", inset] = shadow;
        if (inset || clear.test(colour)) continue;
        // The last part of a blur is too faint for its cut to be seen.
        const reach = Number(spread) + Number(blur) * 0.6;
        keep("the shadow of ", { left: left + Number(x) - reach, top: top + Number(y) - reach, right: right + Number(x) + reach, bottom: bottom + Number(y) + reach });
      }
      function keep(what: string, painted: typeof box) {
        const { seen, by, lost, side } = cut(element, painted, { allowed: selectors });
        // Something wholly out of sight is waiting its turn, not sliced.
        if (!by || lost <= 1 || seen.right - seen.left < 1 || seen.bottom - seen.top < 1) return;
        if (lost <= (worst.get(by)?.lost ?? 0)) return;
        worst.set(by, { lost, text: `${name(by)} cuts ${Math.round(lost)} px off the ${side} of ${what}${name(element)}; the limit is 1.` });
      }
    }
    return [...worst.values()].map(({ text }) => text);
  }, allowed.map(({ selector }) => selector));
}

/**
 * Words a box hides, and words printed across other words. `allowed` names text that is meant to be shortened or to lie on
 * other text.
 */
export async function spoiltText(page: Page, allowed: Exception[] = []) {
  await withHelpers(page);
  return page.evaluate((selectors) => {
    const { shown, name, cut, lines } = (globalThis as Craft).pageCraft;
    const problems = new Set<string>();
    const printed: (Box & { element: Element })[] = [];
    for (const element of document.body.querySelectorAll("*")) {
      // Words along a path have one box for the whole curve, which says nothing about where they are.
      if (!shown(element) || element.closest("textPath, option") || selectors.some((selector) => element.closest(selector))) continue;
      // A one-pixel box keeps its words for a screen reader.
      if (element.getBoundingClientRect().width <= 2) continue;
      for (const line of lines(element)) {
        const { seen, by, lost } = cut(element, line, { holdsText: true });
        if (seen.right - seen.left < 3 || seen.bottom - seen.top < 3) continue;
        const shortened = by && (getComputedStyle(by).textOverflow === "ellipsis" || getComputedStyle(by).webkitLineClamp !== "none");
        if (by && lost > 4 && !shortened) problems.add(`${name(element)} loses ${Math.round(lost)} px to ${name(by)}; the limit is 4.`);
        // The room above and below the letters is not the letters.
        const slack = (seen.bottom - seen.top) * 0.22;
        printed.push({ ...seen, top: seen.top + slack, bottom: seen.bottom - slack, element });
      }
    }
    printed.forEach((a, index) => {
      for (const b of printed.slice(index + 1)) {
        if (a.element.contains(b.element) || b.element.contains(a.element)) continue;
        const across = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const down = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (across > 2 && down > 1) problems.add(`${name(a.element)} and ${name(b.element)} are printed across each other by ${Math.round(across)} px; the limit is 2.`);
      }
    });
    return [...problems];
  }, allowed.map(({ selector }) => selector));
}

/**
 * Words or controls closer than `gap` pixels to the object they must keep clear of. Name the pairs: measuring every pair would
 * flag each deliberate overlap. Call it with a movable part at each end of its travel.
 */
export async function crowdedText(page: Page, pairs: { words: string; part: string; gap: number }[]) {
  await withHelpers(page);
  return page.evaluate((wanted) => {
    const { shown, name, lines } = (globalThis as Craft).pageCraft;
    const problems = new Set<string>();
    for (const { words, part, gap } of wanted) {
      const texts = [...document.querySelectorAll(words)].filter(shown);
      const parts = [...document.querySelectorAll(part)].filter(shown);
      if (!texts.length || !parts.length) problems.add(`Nothing shown matches ${texts.length ? part : words}: update the pair.`);
      for (const text of texts) {
        const printed = lines(text, true);
        for (const line of printed.length ? printed : [text.getBoundingClientRect()]) {
          for (const object of parts) {
            const box = object.getBoundingClientRect();
            const space = Math.max(box.left - line.right, line.left - box.right, box.top - line.bottom, line.top - box.bottom);
            if (space < gap) problems.add(`${name(text)} ${space < 0 ? "touches" : `is ${Math.round(space)} px from`} ${name(object)}; it needs ${gap}.`);
          }
        }
      }
    }
    return [...problems];
  }, pairs);
}

/**
 * Copies of a part that differ from its one agreed version. `styles` holds computed values, such as
 * `{ borderTopLeftRadius: "8px" }`; `height` is in pixels.
 */
export async function mismatchedParts(page: Page, parts: { part: string; selector: string; height?: number; styles?: Record<string, string> }[]) {
  await withHelpers(page);
  return page.evaluate((wanted) => {
    const { shown, name } = (globalThis as Craft).pageCraft;
    return wanted.flatMap(({ part, selector, height, styles = {} }) =>
      [...document.querySelectorAll(selector)].filter(shown).flatMap((element) => {
        const computed = getComputedStyle(element) as unknown as Record<string, string>;
        const problems = Object.entries(styles)
          .filter(([property, value]) => computed[property] !== value)
          .map(([property, value]) => `${name(element)} has ${property} ${computed[property]}; a ${part} has ${value}.`);
        // A tilt or a scale does not change an HTML element's own height; an SVG has only its drawn one.
        const tall = element instanceof HTMLElement ? element.offsetHeight : element.getBoundingClientRect().height;
        if (height !== undefined && Math.abs(tall - height) > 0.5) problems.push(`${name(element)} is ${Math.round(tall)} px tall; a ${part} is ${height}.`);
        return problems;
      }),
    );
  }, parts);
}

/** Elements that start less than `near` pixels off each other without sharing an edge. A larger step is taken as a choice. */
export async function strayEdges(page: Page, { selector, near }: { selector: string; near: number }) {
  await withHelpers(page);
  return page.evaluate(
    ({ selector, near }) => {
      const { shown, name } = (globalThis as Craft).pageCraft;
      const starts = [...document.querySelectorAll(selector)]
        .filter(shown)
        .map((element) => ({ element, left: element.getBoundingClientRect().left }))
        .sort((a, b) => a.left - b.left);
      return starts.slice(1).flatMap(({ element, left }, index) => {
        const before = starts[index];
        const step = left - before.left;
        return step > 0.5 && step < near ? [`${name(element)} starts ${step.toFixed(1)} px right of ${name(before.element)}; they should share an edge or be ${near} apart.`] : [];
      });
    },
    { selector, near },
  );
}
