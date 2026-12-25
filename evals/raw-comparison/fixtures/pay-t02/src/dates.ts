const day = 86_400_000;
export const addDays = (date: string, days: number) => new Date(Date.parse(date) + days * day).toISOString().slice(0, 10);
export const sameDay = (one: string, other: string) => one === other;
export const isMonday = (date: string) => new Date(date).getUTCDay() === 1;
export const monthsBetween = (from: string, to: string) => {
  const [a, b] = [new Date(from), new Date(to)];
  return (b.getUTCFullYear() - a.getUTCFullYear()) * 12 + b.getUTCMonth() - a.getUTCMonth();
};
