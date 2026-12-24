export type PaymentEvent = {
  id: string;
  kind: string;
  at: string;
  customerId?: string;
  currency?: string;
  amount?: number;
  refundId?: string;
};

export function parseEvents(text: string): PaymentEvent[] {
  return text
    .split("\n")
    .filter((line) => line.trim() !== "")
    .map((line) => JSON.parse(line) as PaymentEvent);
}
