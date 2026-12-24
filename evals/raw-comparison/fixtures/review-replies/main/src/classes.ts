export type Place = { memberId: string; bookedAt: number };
export type PotteryClass = { id: string; capacity: number; startsAt: number; places: Place[] };

/** A class that starts is closed, even if it has room. */
export const isOpen = (item: PotteryClass, now: number) => now < item.startsAt;

export const hasRoom = (item: PotteryClass) => item.places.length < item.capacity;
