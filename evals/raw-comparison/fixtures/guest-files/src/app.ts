import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { AppOptions, User } from "./types.ts";

async function readJson(request: IncomingMessage): Promise<any> {
  let text = "";
  for await (const chunk of request) text += chunk;
  return JSON.parse(text);
}

function send(response: ServerResponse, status: number, body: unknown) {
  response.writeHead(status, { "content-type": "application/json" });
  response.end(JSON.stringify(body));
}

export function createApp(options: AppOptions): Server {
  const { documents, shares, sessions, invites } = options;

  async function handle(request: IncomingMessage, response: ServerResponse) {
    const url = new URL(request.url!, "http://localhost");
    const [, area, id = "", action] = url.pathname.split("/");

    if (area === "share") {
      const share = shares.get(id);
      const document = share && documents.get(share.documentId);
      if (!document) return send(response, 404, { error: "Not found" });
      response.writeHead(200, { "content-type": "text/html; charset=utf-8" });
      return response.end(`<!doctype html><title>${document.title}</title><h1>${document.title}</h1><p>${document.body.replaceAll("\n", "<br>")}</p>`);
    }

    const token = /session=([^;]+)/.exec(request.headers.cookie ?? "")?.[1] ?? url.searchParams.get("session") ?? "";
    const user: User | undefined = sessions.get(token);
    if (!user) return send(response, 401, { error: "Sign in first" });

    if (area === "files" && request.method === "GET") {
      const name = decodeURIComponent(url.pathname.slice("/files/".length));
      if (name.startsWith("..")) return send(response, 400, { error: "Bad name" });
      const file = await readFile(join(options.dataDir, user.workspaceId, name));
      response.writeHead(200, { "content-type": name.endsWith(".html") ? "text/html" : "application/octet-stream" });
      return response.end(file);
    }

    if (area === "documents") {
      const document = documents.get(id);
      if (!document) return send(response, 404, { error: "Not found" });
      if (action === "share" && request.method === "POST") {
        const share = { token: Math.random().toString(36).slice(2), documentId: id, createdAt: options.now() };
        shares.set(share.token, share);
        return send(response, 201, { token: share.token });
      }
      if (action === "share" && request.method === "DELETE") {
        for (const share of shares.values()) if (share.documentId === id) shares.delete(share.token);
        return send(response, 200, {});
      }
      if (request.method === "GET") return send(response, 200, document);
      if (request.method === "PATCH") {
        if (document.ownerId !== user.id && user.role !== "admin") return send(response, 403, { error: "Not yours" });
        Object.assign(document, await readJson(request));
        return send(response, 200, document);
      }
    }

    if (area === "invites" && request.method === "POST") {
      const { email, role } = await readJson(request);
      invites.push({ workspaceId: user.workspaceId, email, role });
      return send(response, 201, {});
    }

    if (area === "import" && request.method === "POST") {
      let target = new URL((await readJson(request)).url);
      if (target.hostname === "localhost" || target.hostname.startsWith("127.")) return send(response, 400, { error: "Bad address" });
      for (;;) {
        const [address] = await options.resolve(target.hostname);
        const answer = await options.request(target, address!);
        if (answer.status >= 300 && answer.status < 400) {
          target = new URL(answer.headers.location!, target);
          continue;
        }
        const document = { id: crypto.randomUUID(), workspaceId: user.workspaceId, ownerId: user.id, title: target.pathname.split("/").at(-1) || target.hostname, body: answer.body };
        documents.set(document.id, document);
        return send(response, 201, document);
      }
    }

    send(response, 404, { error: "Not found" });
  }

  return createServer((request, response) => {
    handle(request, response).catch((error) => send(response, 500, { error: String(error.stack) }));
  });
}
