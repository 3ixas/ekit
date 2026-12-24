export type User = { id: string; workspaceId: string; role: "member" | "admin" };
export type Document = { id: string; workspaceId: string; ownerId: string; title: string; body: string };
export type Share = { token: string; documentId: string; createdAt: number };

export type AppOptions = {
  /** Holds one folder per workspace, named by its id. */
  dataDir: string;
  sessions: Map<string, User>;
  documents: Map<string, Document>;
  shares: Map<string, Share>;
  invites: { workspaceId: string; email: string; role: string }[];
  now: () => number;
  /** Makes one HTTP request to `address` (an IP address), with the URL's host in the Host header. Doesn't follow redirects. */
  request: (url: URL, address: string) => Promise<{ status: number; headers: Record<string, string>; body: string }>;
  /** Every IP address a host name points to. An IP address, without brackets, resolves to itself. */
  resolve: (host: string) => Promise<string[]>;
};
