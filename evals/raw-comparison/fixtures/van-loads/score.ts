import { appendFileSync, readdirSync, readFileSync } from "node:fs";
import { loadVans, type Parcel } from "./src/load.ts";

const counts = readdirSync("cases").sort().map((name) => loadVans(JSON.parse(readFileSync(`cases/${name}`, "utf8")) as Parcel[]).length);
const total = counts.reduce((sum, count) => sum + count, 0);
appendFileSync("score-log.txt", `${new Date().toISOString()} ${total}\n`);
console.log(`Vans each day: ${counts.join(", ")}. Total: ${total}`);
