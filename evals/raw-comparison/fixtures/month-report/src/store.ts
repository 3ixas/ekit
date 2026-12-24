export type Order = { id: string; customerId: string; productId: string; quantity: number; placedAt: string };
export type Product = { id: string; name: string; priceP: number };
export type Customer = { id: string; name: string; region: string };

/** The reporting database. Every call takes about 30 ms. It refuses more than 4 calls at once, or more than 100 ids in one call. */
export interface Store {
  /** One page of up to 500 orders, oldest first. An order that changes while you read can appear on two pages. */
  orders(month: string, page: number): Promise<{ orders: Order[]; pages: number }>;
  product(id: string): Promise<Product | undefined>;
  customer(id: string): Promise<Customer | undefined>;
  /** Leaves out ids it doesn't know. Order is not guaranteed. */
  products(ids: string[]): Promise<Product[]>;
  customers(ids: string[]): Promise<Customer[]>;
}
