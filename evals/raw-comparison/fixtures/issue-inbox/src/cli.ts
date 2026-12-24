import { readFileSync } from "node:fs";
import { forAmericanKitchens, print, type Recipe, scale } from "./recipe.ts";

const [file, people] = process.argv.slice(2).filter((word) => !word.startsWith("--"));
if (!file || !people) throw new Error("Say which recipe, and how many people.");
const scaled = scale(JSON.parse(readFileSync(file, "utf8")) as Recipe, Number(people));
console.log(print(process.argv.includes("--us") ? forAmericanKitchens(scaled) : scaled));
