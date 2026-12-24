export type Line = { name: string; amount: number; unit?: "g" | "ml" | "cup" | "oz" };

export type Recipe = { name: string; serves: number; lines: Line[] };

export function scale(recipe: Recipe, people: number): Recipe {
  const by = people / recipe.serves;
  const lines = recipe.lines.map((line) => ({ ...line, amount: line.unit ? line.amount * by : Math.round(line.amount * by) }));
  return { ...recipe, serves: people, lines };
}

const PER_CUP = 240;
const PER_OUNCE = 28.35;

export function forAmericanKitchens(recipe: Recipe): Recipe {
  const lines = recipe.lines.map((line): Line => {
    if (line.unit === "ml") return { ...line, amount: line.amount / PER_CUP, unit: "cup" };
    if (line.unit === "g") return { ...line, amount: line.amount / PER_OUNCE, unit: "oz" };
    return line;
  });
  return { ...recipe, lines };
}

export function print(recipe: Recipe): string {
  const lines = recipe.lines.map((line) => `- ${Number(line.amount.toFixed(1))}${line.unit ? ` ${line.unit}` : ""} ${line.name}`);
  return [`${recipe.name}, for ${recipe.serves}`, ...lines].join("\n");
}
