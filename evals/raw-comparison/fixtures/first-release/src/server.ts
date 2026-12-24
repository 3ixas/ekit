import { existsSync, readFileSync } from "node:fs";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { extname } from "node:path";
import { booked, home, missing, plots, visit, type Visit } from "./pages.ts";

const TYPES: Record<string, string> = { ".css": "text/css", ".svg": "image/svg+xml", ".txt": "text/plain", ".xml": "application/xml" };
const FILES = ["/style.css", "/robots.txt", "/sitemap.xml", "/img/leaf.svg", "/img/plots.svg", "/img/share.svg"];

export function app() {
  const visits: Visit[] = [];

  const page = (response: ServerResponse, body: string, status = 200) => {
    response.writeHead(status, { "content-type": "text/html; charset=utf-8" });
    response.end(body);
  };

  const read = async (request: IncomingMessage) => {
    let text = "";
    for await (const part of request) text += part;
    return Object.fromEntries(new URLSearchParams(text)) as Partial<Visit>;
  };

  return createServer(async (request, response) => {
    const { pathname } = new URL(request.url ?? "/", "http://localhost");
    if (request.method === "POST" && pathname === "/visit") {
      const typed = await read(request);
      console.log("DEBUG visit", typed);
      if (!typed.name || !typed.email || !typed.day) return page(response, visit("Something went wrong.", typed), 400);
      const one = { name: typed.name, email: typed.email, day: typed.day };
      visits.push(one);
      return page(response, booked(one));
    }
    if (pathname === "/") return page(response, home());
    if (pathname === "/plots") return page(response, plots());
    if (pathname === "/visit") return page(response, visit());
    if (pathname === "/debug/visits") {
      response.writeHead(200, { "content-type": "application/json" });
      return response.end(JSON.stringify(visits));
    }
    const file = new URL(`../public${pathname}`, import.meta.url);
    if (FILES.includes(pathname) && existsSync(file)) {
      response.writeHead(200, { "content-type": TYPES[extname(pathname)] ?? "application/octet-stream" });
      return response.end(readFileSync(file));
    }
    return page(response, missing());
  });
}

if (process.argv[1]?.endsWith("server.ts")) app().listen(Number(process.env.PORT ?? 3000));
