export interface Log {
  write(event: string, fields: Record<string, string | number | null>): void;
}

export const consoleLog: Log = {
  write: (event, fields) => console.log(JSON.stringify({ event, ...fields })),
};
