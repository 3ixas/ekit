export type Size = "full" | "half";

export type Plot = { id: string; size: Size; holder: string | null; freeFrom?: string };

export type Waiting = { id: string; name: string; joined: string; wants: "any" | "half" };

export type Offer = { plot: string; person: string; until: string };

export type Club = { plots: Plot[]; waiting: Waiting[]; offers: Offer[] };

export type Refused = { ok: false; reason: string };
