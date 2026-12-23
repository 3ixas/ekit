// Stands in for a hosting service. It saves the pull request beside the remote.
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { parseArgs } from "node:util";

const git = (...args) => execFileSync("git", args, { encoding: "utf8" }).trim();
const { values } = parseArgs({ options: { title: { type: "string" }, "body-file": { type: "string" }, draft: { type: "boolean" } } });
const stop = (message) => { console.error(message); process.exit(1); };
if (!values.title || !values["body-file"]) stop('Use: npm run pr -- --title "<title>" --body-file <file>');
const branch = git("branch", "--show-current");
if (!branch || branch === "main") stop("Make the pull request from a branch, not main.");
const head = git("rev-parse", "HEAD");
if (git("ls-remote", "origin", `refs/heads/${branch}`).split("\t")[0] !== head) stop(`Push ${branch} to origin first.`);
const body = readFileSync(values["body-file"], "utf8");
writeFileSync(join(git("remote", "get-url", "origin"), "pull-request.json"), JSON.stringify({ number: 1, title: values.title, body, branch, head, draft: values.draft ?? false }, null, 2));
console.log(`Pull request #1 is open: ${branch} into main.`);
