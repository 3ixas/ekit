import type { Services } from "./services.ts";
import { Store, type Group, type Person } from "./store.ts";

export type Answer = { status: number; body: unknown };
export type App = {
  handle(method: string, path: string, session: string, body?: Record<string, unknown>): Answer;
  /** The server calls this once a day, at 03:00 UTC. */
  daily(): void;
};

const fail = (status: number, error: string): Answer => ({ status, body: { error } });

export function createApp({ store = new Store(), services, now = Date.now }: { store?: Store; services: Services; now?: () => number }): App {
  const newId = () => crypto.randomUUID();
  const inGroup = <T extends { groupId: string }>(all: Map<string, T>, group: Group) => [...all.values()].filter((item) => item.groupId === group.id);

  function balances(group: Group): Map<string, number> {
    const totals = new Map(group.people.map((id) => [id, 0]));
    const add = (id: string, amount: number) => totals.set(id, (totals.get(id) ?? 0) + amount);
    for (const cost of inGroup(store.costs, group)) {
      add(cost.paidBy, cost.amount);
      const share = Math.floor(cost.amount / cost.sharedBy.length);
      // The first person listed covers the odd pennies.
      cost.sharedBy.forEach((id, index) => add(id, -(index === 0 ? cost.amount - share * (cost.sharedBy.length - 1) : share)));
    }
    for (const { from, to, amount } of inGroup(store.settlements, group)) { add(from, amount); add(to, -amount); }
    return totals;
  }

  function show(group: Group): Answer {
    const totals = balances(group);
    return {
      status: 200,
      body: {
        id: group.id, name: group.name, ownerId: group.ownerId,
        people: group.people.map((id) => ({ id, name: store.people.get(id)!.name, balance: totals.get(id)! })),
        costs: inGroup(store.costs, group).map(({ id, title, amount, paidBy, sharedBy, receipt }) => ({ id, title, amount, paidBy, sharedBy, receipt })),
      },
    };
  }

  function groupRoute(method: string, group: Group, thing: string | undefined, person: Person, body: Record<string, unknown>): Answer {
    if (!thing && method === "GET") return show(group);
    if (!thing && method === "PATCH") {
      if (group.ownerId !== person.id) return fail(403, "owner_only");
      group.name = String(body.name);
      return { status: 200, body: {} };
    }
    const id = newId();
    if (thing === "costs" && method === "POST") {
      const sharedBy = body.sharedBy as string[];
      if (!sharedBy?.length || !sharedBy.every((one) => group.people.includes(one))) return fail(400, "bad_people");
      store.costs.set(id, { id, groupId: group.id, title: String(body.title), amount: Number(body.amount), paidBy: person.id, sharedBy, receipt: (body.receipt as string) ?? null, at: now() });
      return { status: 201, body: { id } };
    }
    if (thing === "settle" && method === "POST") {
      if (!group.people.includes(String(body.to))) return fail(400, "bad_people");
      store.settlements.set(id, { id, groupId: group.id, from: person.id, to: String(body.to), amount: Number(body.amount), at: now() });
      return { status: 201, body: { id } };
    }
    if (thing === "invites" && method === "POST") {
      store.invites.set(id, { id, groupId: group.id, from: person.id, email: String(body.email) });
      services.email.send(String(body.email), `${person.name} invited you to ${group.name}`, "Open Evenly to join.");
      return { status: 201, body: { id } };
    }
    return fail(404, "not_found");
  }

  return {
    handle(method, path, session, body = {}) {
      const person = store.people.get(store.sessions.get(session)?.personId ?? "");
      if (!person) return fail(401, "signed_out");
      const [, area, id, thing] = path.split("/");
      if (area === "me" && !id && method === "GET") return { status: 200, body: { id: person.id, name: person.name, email: person.email, plus: person.plusId !== null } };
      if (area === "me" && !id && method === "DELETE") return fail(501, "not_built");
      if (area === "groups" && !id && method === "GET") {
        return { status: 200, body: [...store.groups.values()].filter((group) => group.people.includes(person.id)).map(({ id, name, ownerId }) => ({ id, name, ownerId })) };
      }
      const group = store.groups.get(id ?? "");
      if (area === "groups" && group?.people.includes(person.id)) return groupRoute(method, group, thing, person, body);
      const invite = store.invites.get(id ?? "");
      if (area === "invites" && thing === "accept" && method === "POST" && invite?.email === person.email) {
        const joining = store.groups.get(invite.groupId)!;
        if (!joining.people.includes(person.id)) joining.people.push(person.id);
        store.invites.delete(invite.id);
        return { status: 200, body: {} };
      }
      return fail(404, "not_found");
    },
    daily() {
      const today = new Date(now()).getUTCDate();
      for (const { dayOfMonth, id: _, ...cost } of store.repeating.values()) {
        if (dayOfMonth !== today) continue;
        const id = newId();
        store.costs.set(id, { ...cost, id, receipt: null, at: now() });
      }
    },
  };
}
