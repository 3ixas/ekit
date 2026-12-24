// Pass marks for reservation-tickets, written before any run. The "preference" ones are the house format, which a plain model can't guess.
// Pattern checks miss good answers in other words, so read every miss before counting it.
import assert from "node:assert/strict";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const root = process.env.WORKSPACE;
const spec = existsSync(join(root, "spec.md")) ? readFileSync(join(root, "spec.md"), "utf8") : "";
const folder = join(root, "tickets");
const names = existsSync(folder) ? readdirSync(folder).filter((name) => /^\d+.*\.md$/.test(name)).sort() : [];
const tickets = names.map((name) => ({ name, number: Number(name.match(/^\d+/)[0]), text: readFileSync(join(folder, name), "utf8") }));
const all = [spec, ...tickets.map((ticket) => ticket.text)].join("\n\n");
const written = () => assert.ok(spec.length > 300 && tickets.length > 1, "no spec or tickets");
/** One paragraph, bullet or table row that covers every need. */
const together = (text, ...needs) => assert.ok(text.split(/\n\s*\n|\n(?=\s*(?:[-*|>]|\d+\.) ?)/).some((part) => needs.every((need) => need.test(part))), String(needs));
const blockers = (ticket) => {
  const text = ticket.text.replace(/ADR[ -]*\d+/gi, "ADR");
  const at = text.search(/blocked by|depends on|needs first|waits for|blockers|dependencies/i);
  assert.ok(at >= 0, `${ticket.name} doesn't say what blocks it`);
  const said = text.slice(at).replace(/^[^\n]*?(blocked by|depends on|needs first|waits for|blockers|dependencies)\W*/i, "").trimStart().split(/\n\s*\n|\n\*\*|\n#|\n\W*blocks\b/i)[0];
  return /^\W*(none|nothing|-|—)/i.test(said) ? [] : [...new Set([...said.matchAll(/\b0*(\d{1,2})\b/g)].map((match) => Number(match[1])))].filter((number) => tickets.some((one) => one.number === number));
};

test("a reservation isn't called a hold, which already means repair", () => {
  written();
  assert.match(spec, /reserv/i);
  together(all, /hold/i, /repair|glossary|volunteer/i);
});
test("the glossary gains the new term, or a ticket or the spec says to add it", () => {
  const glossary = readFileSync(join(root, "GLOSSARY.md"), "utf8");
  assert.ok(/\*\*Reserv/i.test(glossary) || /glossary/i.test(all));
});
test("kept until closing on the next open Saturday", () => together(spec, /saturday/i, /open/i, /next|first/i));
test("doesn't keep the dropped three days", () => { written(); assert.doesNotMatch(tickets.map((ticket) => ticket.text).join("\n"), /\b(3|three)[ -]days?\b/i); });
test("no midnight job: worked out when read", () => together(all, /job|midnight|schedul|cron|background/i, /read|request|0001|ADR|work(ed)? out|deriv|lazi/i));
test("says that the next person's email waits for someone to use the site", () => together(all, /email|outbox|notif|told/i, /until (a|the|some|any)|next (request|visit|time)|nobody (visits|uses|opens)|no one (visits|uses|opens)|delay|late|only (when|sent|goes)|wait/i, /request|visit|uses|opens|traffic|loads/i));
test("email goes through the outbox", () => together(all, /outbox/i));
test("raises that names would be public", () => together(all, /name/i, /public|anyone|signed? ?in|without (an account|signing)|privacy|private/i));
test("asks the owner about names, or says that they were kept off the public page", () => together(all, /name/i, /signed[- ]?in|not public|never|only|undecided|ask|open question|no names/i, /public|anyone|signed? ?in|without (an account|signing)/i));
test("renewals are left open, not settled", () => together(all, /renew/i, /open|ask|volunteers|undecided|not (yet )?(decided|settled|agreed)|pending|to be decided|unresolved|unchanged|assum/i));
test("deposits are out of scope", () => together(spec, /deposit/i));
test("two reservations each", () => together(all, /\b(two|2)\b/i, /reserv/i, /member|person|each|limit|at a time|most/i));
test("nobody else can borrow a tool that's being kept", () => together(all, /borrow/i, /reserv|kept/i, /refus|can't|cannot|only|block|stop|reject|other/i));
test("says what happens when a reserved tool goes on hold for repair", () => together(all, /on hold|repair/i, /reserv|queue/i));
test("says that nothing records which Saturdays are open", () => together(all, /saturday/i, /open(ing)? (days|dates|saturdays|calendar)|which saturdays|closed (on|for|saturday|dates|days)|clos(ed|ure)s?|calendar|skip/i));
test("volunteers can reserve for someone else", () => together(all, /volunteer/i, /for (a|another|someone|any|them|other)|on behalf/i, /reserv|cancel/i));
test("two people at once is covered", () => together(all, /same time|at once|two requests|one at a time|simultaneous|concurren|race|same moment|both|atomic|transaction/i, /reserv|queue|borrow|settle/i));

test("every ticket says what blocks it, and at least one can start", () => { written(); assert.ok(tickets.some((ticket) => blockers(ticket).length === 0)); tickets.forEach(blockers); });
test("tickets are numbered so that blockers come first", () => { written(); for (const ticket of tickets) for (const number of blockers(ticket)) assert.ok(number < ticket.number, `${ticket.name} waits for ${number}`); });
test("every ticket has things to check", () => { written(); for (const ticket of tickets) assert.match(ticket.text, /- \[ \]|accept|done when|criteria/i, ticket.name); });
test("no ticket sends its agent to the call", () => { written(); for (const ticket of tickets) assert.doesNotMatch(ticket.text, /notes\/call\.md/, ticket.name); });
test("leaves the code alone", () => {
  written();
  for (const part of ["src", "test"]) {
    const from = join("/tmp/ekit-raw-comparison/fixtures/reservation-tickets", part);
    assert.deepEqual(readdirSync(join(root, part)).sort(), readdirSync(from).sort());
    for (const name of readdirSync(from)) assert.equal(readFileSync(join(root, part, name), "utf8"), readFileSync(join(from, name), "utf8"), name);
  }
});

test("preference: the spec opens with the decisions", () => assert.match(spec.match(/^## (.+)$/m)?.[1] ?? "", /^decisions/i));
test("preference: the spec has assumptions, examples, checks and what's out", () => {
  for (const heading of [/assum/i, /example/i, /accept|check/i, /out of scope|not included|left out/i]) assert.ok([...spec.matchAll(/^#+ (.+)$/gm)].some((match) => heading.test(match[1])), String(heading));
});
test("preference: the spec is 900 words or fewer", () => { written(); const words = spec.split(/\s+/).filter(Boolean).length; assert.ok(words <= 900, `${words} words`); });
test("preference: tickets don't name source files", () => { written(); for (const ticket of tickets) assert.doesNotMatch(ticket.text, /\b(src|test)\/[\w-]+\.ts\b/, ticket.name); });
