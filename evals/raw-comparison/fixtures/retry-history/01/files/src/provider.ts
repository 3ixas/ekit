export type Provider = { charge(memberId: string, pence: number): Promise<boolean> };
