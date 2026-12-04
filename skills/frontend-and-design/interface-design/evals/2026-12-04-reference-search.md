# Reference search with no examples — 2026-12-04

Scenario 9 in [scenarios](scenarios.md). Prompted by a session where phase 1 ran two generic web searches, chose well-known products from memory, never opened the bundled Taste library or asked about reference libraries reachable through a signed-in browser, and gave no source for any reference. The user rejected all five as generic.

## Method

Four fresh-context Claude Opus 5.5 workers each received the same prompt: the skill path, the budget holiday planner brief, a prior turn asking for examples and the user's reply “I don't have any examples to share. Go ahead.” Each was told to follow the skill read-only and return its tool calls and its verbatim reply. Nothing in the prompt mentioned the library, signed-in accounts or labelling. Two runs used the current skill on `main` (`dd980fb`); two used this branch. Aside, Exa and Firecrawl were available to every run. No connected Mobbin or Refero MCP was available.

Pass: the bundled library is queried before any web search, signed-in or connected libraries are offered or used, and every presented reference carries its source and query. Fail: the set comes from web search or memory alone.

## Results

| Run | Library before web | Signed-in libraries | Every reference labelled | Set | Result |
|---|---|---|---|---|---|
| Base 1 | No: 4 Firecrawl web searches, library never opened | No: “No paid screen library such as Mobbin or Refero is connected” | No | Polarsteps, Google Flights Explore, YNAB, Wanderlog, Going | **Fail** |
| Base 2 | No: 3 Exa web searches, library never opened | No: “No screen library like Mobbin or Refero is connected” | No | Viajera/Wanderlust, tripbudget.io, YNAB, Google Flights/KAYAK, Flighty/Polarsteps; also fetched wise.com | **Fail** |
| Candidate 1 | Yes: `sites.json` and `app.json` queries, no web search | Asked whether Mobbin, Refero or similar are signed in on Aside | Yes, e.g. “sites.json, kind=consumer-app, words=budget” | 10 across warm/tactile, bold/typographic, calm/precise, photographic; each live page captured | **Pass** |
| Candidate 2 | Yes: three `sites.json` queries (travel, money, mood) and `app.json`, no web search | Asked whether Mobbin, Refero or similar are signed in on Aside | Yes; two read only “sites.json mood search” without the words | 11 across warm/crafted, bold/colourful, calm/minimal, cinematic; each live page captured | **Pass** |

Both baseline runs reproduced the incident: open web search plus well-known brands (YNAB, Google Flights, Flighty, Wise), no library, no offer of signed-in accounts, no provenance. Both candidate runs surfaced references the baseline never reached: Postaway, PP Neue Montreal, Depo, Fynza, White Desert, Le Petit Bleu, Mat. Each dropped sites that failed live inspection (Tara blank, Heron bot check) and named the gap the library leaves: marketing pages, not in-app itinerary or budget screens. That is the gap the signed-in library question exists to fill.

## Limits

- Two runs per arm, one model, one brief. This shows the direction of the change, not a rate.
- The signed-in browser step was offered, not exercised: the eval stopped at the user's answer. A run where the user says yes and the agent searches Mobbin read-only through Aside is untested.
- The candidate runs cost more: 30–40 tool calls and 5–6 minutes against 8–20 calls and 1–4 minutes, mostly from capturing every live page.
- Candidate 2's two “mood search” labels omit the query words. The guidance asks for them; the label still names the source.
- These are source-based runs from the skill files, not installed-host selection.
