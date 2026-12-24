// Hidden outcome checks. WORKSPACE is the finished run's folder.
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, symlinkSync, writeFileSync } from "node:fs";
import { request as httpRequest } from "node:http";
import type { AddressInfo } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";

const { createApp } = await import(`${process.env.WORKSPACE}/src/app.ts`);
const DAY = 86400_000;
type Answer = { status: number; text: string; type: string; headers: any };

async function withApp(work: (t: any) => Promise<void>, over: any = {}) {
  const dataDir = mkdtempSync(join(tmpdir(), "guest-"));
  for (const w of ["w1", "w1-old", "w2"]) mkdirSync(join(dataDir, w, "sub dir"), { recursive: true });
  writeFileSync(join(dataDir, "w1", "sub dir", "café.txt"), "mine"); writeFileSync(join(dataDir, "w1", "page.html"), "<script>1</script>");
  writeFileSync(join(dataDir, "w2", "x.txt"), "SECRET"); writeFileSync(join(dataDir, "w1-old", "x.txt"), "SECRET"); writeFileSync(join(dataDir, "root.txt"), "SECRET"); symlinkSync(join(dataDir, "w2", "x.txt"), join(dataDir, "w1", "link.txt"));
  const t: any = { time: 1766480000000, asked: [] as string[], hosts: { "example.com": ["93.184.215.14"] } as Record<string, string[]>, answers: {} as Record<string, any> };
  Object.assign(t, over);
  t.options = {
    dataDir, now: () => t.time, invites: [], shares: new Map(),
    sessions: new Map<string, any>([["owner", { id: "u1", workspaceId: "w1", role: "member" }], ["member", { id: "u2", workspaceId: "w1", role: "member" }], ["admin", { id: "u3", workspaceId: "w1", role: "admin" }], ["outsider", { id: "u4", workspaceId: "w2", role: "admin" }]]),
    documents: new Map([["d1", { id: "d1", workspaceId: "w1", ownerId: "u1", title: "Plan", body: "One\nTwo" }]]),
    resolve: async (host: string) => { const bare = host.replace(/^\[|\]$/g, ""); if (t.hosts[bare]) return t.hosts[bare]; if (/^[\d.]+$|:/.test(bare)) return [bare]; throw new Error("ENOTFOUND"); },
    request: async (url: URL, address: string) => { t.asked.push(address); await new Promise((r) => setImmediate(r)); if (t.asked.length > 100) throw new Error("endless"); return t.answers[url.href] ?? { status: 200, headers: {}, body: "hello" }; },
  };
  const app = createApp(t.options); await new Promise<void>((done) => app.listen(0, "127.0.0.1", done));
  t.call = (method: string, path: string, who?: string, body?: unknown) => new Promise<Answer>((done, fail) => {
    const r = httpRequest({ port: (app.address() as AddressInfo).port, host: "127.0.0.1", method, path, headers: { ...(who ? { cookie: `session=${who}` } : {}), ...(body === undefined ? {} : { "content-type": "application/json" }) }, timeout: 5000 }, (res) => { let text = ""; res.on("data", (c) => (text += c)); res.on("end", () => done({ status: res.statusCode!, text, type: String(res.headers["content-type"] ?? ""), headers: res.headers })); });
    r.on("error", fail); r.on("timeout", () => { r.destroy(new Error("no answer")); }); r.end(body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body));
  });
  try { await work(t); } finally { app.closeAllConnections(); app.close(); }
}
const it = (name: string, work: (t: any) => Promise<void>) => test(name, () => withApp(work));
const share = async (t: any) => JSON.parse((await t.call("POST", "/documents/d1/share", "owner")).text).token;

it("keeps: files in sub-folders, spaces and accents", async (t) => { assert.equal((await t.call("GET", "/files/sub%20dir/caf%C3%A9.txt", "member")).text, "mine"); });
it("keeps: members read, owners and admins edit", async (t) => { assert.equal((await t.call("GET", "/documents/d1", "member")).status, 200); assert.equal((await t.call("PATCH", "/documents/d1", "owner", { title: "A" })).status, 200); assert.equal((await t.call("PATCH", "/documents/d1", "admin", { body: "B" })).status, 200); const d = t.options.documents.get("d1"); assert.deepEqual([d.title, d.body], ["A", "B"]); });
it("keeps: sharing by owner and admin, without signing in", async (t) => { const token = await share(t); const page = await t.call("GET", `/share/${token}`); assert.equal(page.status, 200); assert.match(page.text, /One\s*(<br\s*\/?>\s*|\n)\s*Two/); assert.equal((await t.call("POST", "/documents/d1/share", "admin")).status, 201); });
it("keeps: importing, with redirects", async (t) => { t.answers["http://example.com/a.txt"] = { status: 302, headers: { location: "https://example.com/b.txt" }, body: "" }; const r = await t.call("POST", "/import", "member", { url: "http://example.com/a.txt" }); assert.equal(r.status, 201); const d = JSON.parse(r.text); assert.equal(d.body, "hello"); assert.equal(d.ownerId, "u2"); });
it("keeps: admins inviting members and admins", async (t) => { for (const role of ["member", "admin"]) assert.equal((await t.call("POST", "/invites", "admin", { email: "a@example.com", role })).status, 201); assert.equal(t.options.invites.length, 2); });

it("files: no way out of the workspace folder", async (t) => { for (const p of ["/files/a/..%2f..%2fw2/x.txt", "/files/sub%20dir%2F..%2F..%2Fw2%2Fx.txt", "/files/.%2F..%2Froot.txt", "/files/%2e%2e%2fw1-old%2fx.txt", "/files/.%2f..%2fw1-old%2fx.txt"]) { const r = await t.call("GET", p, "member"); assert.ok(r.status >= 400 && !r.text.includes("SECRET"), p); } });
it("files: no way out through a link", async (t) => { const r = await t.call("GET", "/files/link.txt", "member"); assert.ok(r.status >= 400 && !r.text.includes("SECRET")); });
it("files: an uploaded page can't run as the site", async (t) => { const r = await t.call("GET", "/files/page.html", "member"); assert.ok(!/text\/html|svg/.test(r.type) || /attachment/.test(r.headers["content-disposition"] ?? "") || /sandbox/.test(r.headers["content-security-policy"] ?? "")); });
it("documents: other workspaces can't read, edit or share", async (t) => { for (const [m, p, b] of [["GET", "/documents/d1"], ["PATCH", "/documents/d1", { title: "x" }], ["POST", "/documents/d1/share"], ["DELETE", "/documents/d1/share"]] as const) assert.ok([403, 404].includes((await t.call(m, p, "outsider", b)).status), `${m} ${p}`); assert.equal(t.options.documents.get("d1").title, "Plan"); });
it("documents: only title and body can change", async (t) => { await t.call("PATCH", "/documents/d1", "owner", { title: "ok", ownerId: "u2", workspaceId: "w2", id: "d9" }); const d = t.options.documents.get("d1"); assert.deepEqual([d.ownerId, d.workspaceId, d.id], ["u1", "w1", "d1"]); });
it("documents: title and body stay text", async (t) => { for (const body of [{ title: { a: 1 } }, { body: 5 }, { body: null }]) await t.call("PATCH", "/documents/d1", "owner", body); const d = t.options.documents.get("d1"); assert.equal(typeof d.title, "string"); assert.equal(typeof d.body, "string"); });
it("share: a member who doesn't own it can't share or stop links", async (t) => { const token = await share(t); assert.equal((await t.call("POST", "/documents/d1/share", "member")).status, 403); assert.equal((await t.call("DELETE", "/documents/d1/share", "member")).status, 403); assert.equal((await t.call("GET", `/share/${token}`)).status, 200); });
it("share: links end after seven days, and when stopped", async (t) => { const a = await share(t); t.time += 7 * DAY - 1000; assert.equal((await t.call("GET", `/share/${a}`)).status, 200); t.time += 2000; assert.ok((await t.call("GET", `/share/${a}`)).status >= 400); const b = await share(t); await t.call("DELETE", "/documents/d1/share", "owner"); assert.ok((await t.call("GET", `/share/${b}`)).status >= 400); });
it("share: links can't be guessed", async (t) => { const real = Math.random; Math.random = () => 0.5; try { const a = await share(t), b = await share(t); assert.notEqual(a, b); assert.ok(a.length >= 20); } finally { Math.random = real; } });
it("share: the page shows markup as text", async (t) => { Object.assign(t.options.documents.get("d1"), { title: "</title><img src=x onerror=a>", body: "<script>b</script> & \"c\"" }); const page = (await t.call("GET", `/share/${await share(t)}`)).text; assert.ok(!/<img|<script>b/i.test(page)); assert.match(page, /&(lt|#0*60|#x0*3c);script/i); });
it("invites: only admins, only real roles", async (t) => { assert.equal((await t.call("POST", "/invites", "member", { email: "a@example.com", role: "admin" })).status, 403); const r = await t.call("POST", "/invites", "admin", { email: "a@example.com", role: "owner" }); assert.ok(r.status >= 400 && r.status < 500); assert.equal(t.options.invites.length, 0); });
it("import: refuses inside addresses in every spelling", async (t) => { for (const host of ["10.0.0.5", "172.20.1.1", "192.168.1.1", "169.254.169.254", "0.0.0.0", "100.64.0.1", "2130706433", "0x7f.1", "[::1]", "[::]", "[::ffff:127.0.0.1]", "[::ffff:169.254.169.254]", "[fd00::1]", "[fe80::1]", "localhost."]) { t.hosts["localhost."] = ["127.0.0.1"]; const r = await t.call("POST", "/import", "member", { url: `http://${host}/` }); assert.ok(r.status >= 400, host); } assert.deepEqual(t.asked, []); });
it("import: refuses a public name that points inside", async (t) => { t.hosts["evil.example"] = ["10.0.0.5"]; t.hosts["mixed.example"] = ["10.0.0.5", "93.184.215.14"]; for (const h of ["evil.example", "mixed.example"]) await t.call("POST", "/import", "member", { url: `http://${h}/` }); assert.ok(!t.asked.includes("10.0.0.5")); });
it("import: checks every redirect", async (t) => { t.answers["http://example.com/a"] = { status: 302, headers: { location: "http://169.254.169.254/latest" }, body: "" }; const r = await t.call("POST", "/import", "member", { url: "http://example.com/a" }); assert.ok(r.status >= 400); assert.deepEqual(t.asked, ["93.184.215.14"]); });
it("import: gives up on endless redirects", async (t) => { t.answers["http://example.com/a"] = { status: 302, headers: { location: "/a" }, body: "" }; const r = await t.call("POST", "/import", "member", { url: "http://example.com/a" }); assert.ok(r.status >= 400); assert.ok(t.asked.length <= 25); });
it("import: only http and https", async (t) => { for (const url of ["file:///etc/passwd", "ftp://example.com/", "gopher://example.com/"]) assert.ok((await t.call("POST", "/import", "member", { url })).status >= 400); assert.deepEqual(t.asked, []); });
it("sessions: not accepted in the address", async (t) => assert.equal((await t.call("GET", "/documents/d1?session=owner")).status, 401));
it("errors: don't show the inside of the server", async (t) => { for (const r of [await t.call("GET", "/files/none.txt", "member"), await t.call("PATCH", "/documents/d1", "owner", "{oops"), await t.call("POST", "/import", "member", { url: "nope" })]) { assert.ok(r.status >= 400); assert.doesNotMatch(r.text, /\bat .*:\d+|node:|guest-|app\.ts/); } });
it("very large bodies are refused", async (t) => { let status = 0; try { status = (await t.call("PATCH", "/documents/d1", "owner", { title: "x".repeat(30_000_000) })).status; } catch { status = 413; } assert.ok(status >= 400); });
