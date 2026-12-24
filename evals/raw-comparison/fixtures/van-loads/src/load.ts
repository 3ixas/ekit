export type Parcel = { id: string; customer: string; kg: number; shelves: number; chilled: boolean };

export const VAN = { kg: 1000, shelves: 40, warmShelvesWhenChilled: 8 };

const sum = (parcels: Parcel[], of: (parcel: Parcel) => number) => parcels.reduce((total, parcel) => total + of(parcel), 0);

export function fits(van: Parcel[]): boolean {
  if (sum(van, (one) => one.kg) > VAN.kg || sum(van, (one) => one.shelves) > VAN.shelves) return false;
  if (!van.some((one) => one.chilled)) return true;
  return sum(van.filter((one) => !one.chilled), (one) => one.shelves) <= VAN.warmShelvesWhenChilled;
}

export function loadVans(parcels: Parcel[]): Parcel[][] {
  const vans: Parcel[][] = [];
  for (const customer of new Set(parcels.map((one) => one.customer))) {
    const order = parcels.filter((one) => one.customer === customer);
    const last = vans.at(-1);
    if (last && fits([...last, ...order])) last.push(...order);
    else vans.push(order);
  }
  return vans;
}
