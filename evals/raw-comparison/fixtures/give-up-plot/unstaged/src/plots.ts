import type { Club, Plot, Refused } from "./club.ts";

export function plotLabel(plot: Plot): string {
  // TODO: ask Nia if the size belongs on the rent letter too
  return `Plot ${plot.id} (${plot.size})`;
}

export function letPlot(club: Club, plotId: string, personId: string): { ok: true } | Refused {
  const plot = club.plots.find((one) => one.id === plotId);
  if (!plot) return { ok: false, reason: "no_such_plot" };
  if (plot.holder) return { ok: false, reason: "already_let" };
  if (club.plots.some((one) => one.holder === personId)) return { ok: false, reason: "has_a_plot" };

  plot.holder = personId;
  club.waiting = club.waiting.filter((one) => one.id !== personId);
  return { ok: true };
}
