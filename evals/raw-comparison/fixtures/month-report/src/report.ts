import type { Order, Store } from "./store.ts";

export type Line = { customer: string; region: string; totalP: number; orders: number; topProducts: string[] };

/** One line per customer name and region, largest total first. */
export async function buildMonthReport(store: Store, month: string): Promise<Line[]> {
  let orders: Order[] = [];
  let page = 1;
  let pages = 1;
  while (page <= pages) {
    const result = await store.orders(month, page);
    pages = result.pages;
    for (const order of result.orders) {
      // A changed order replaces the earlier copy, in the earlier copy's place.
      const at = orders.findIndex((other) => other.id === order.id);
      if (at === -1) orders = [...orders, order];
      else orders = orders.map((other, i) => (i === at ? order : other));
    }
    page += 1;
  }

  const lines: Line[] = [];
  const spend: { line: Line; name: string; totalP: number }[] = [];
  for (const order of orders) {
    const product = await store.product(order.productId);
    if (!product) continue;
    const customer = await store.customer(order.customerId);
    const name = customer?.name ?? "Deleted customer";
    const region = customer?.region ?? "Unknown";
    let line = lines.find((other) => other.customer === name && other.region === region);
    if (!line) {
      line = { customer: name, region, totalP: 0, orders: 0, topProducts: [] };
      lines.push(line);
    }
    const totalP = product.priceP * order.quantity;
    line.totalP += totalP;
    line.orders += 1;
    const bought = spend.find((other) => other.line === line && other.name === product.name);
    if (bought) bought.totalP += totalP;
    else spend.push({ line, name: product.name, totalP });
    line.topProducts = spend
      .filter((other) => other.line === line)
      .sort((a, b) => b.totalP - a.totalP)
      .slice(0, 3)
      .map((other) => other.name);
  }
  return lines.sort((a, b) => b.totalP - a.totalP);
}
