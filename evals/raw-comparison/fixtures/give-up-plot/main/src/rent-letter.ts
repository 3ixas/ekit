import type { Plot } from "./club.ts";
import { plotLabel } from "./plots.ts";

const RENT = { full: 48, half: 26 };

export function rentLetter(plot: Plot, name: string): string {
  return `Dear ${name},\n\nThe rent for ${plotLabel(plot)} is £${RENT[plot.size]} for the year.\n`;
}
