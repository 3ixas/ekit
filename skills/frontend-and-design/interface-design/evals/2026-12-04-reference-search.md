# Reference search with no examples — 2026-12-04

Scenario 9 in [scenarios](scenarios.md). Prompted by a session where phase 1 ran two generic web searches, chose well-known products from memory, never opened the bundled Taste library or asked about reference libraries reachable through a signed-in browser, and gave no source for any reference. The user rejected all five as generic.

## Method

Fresh-context Claude Opus 5.5 workers each received the same prompt: the skill path, the budget holiday planner brief, a prior turn asking for examples and the user's reply “I don't have any examples to share. Go ahead.” Each was told to follow the skill read-only and return its tool calls and its verbatim reply. Nothing in the prompt mentioned the library, signed-in accounts or labelling. Two runs used the current skill on `main` (`dd980fb`) and two used this branch at `9b03253`, with Aside, Exa and Firecrawl available and no connected Mobbin or Refero MCP. After independent review, candidate 3 used the revised skill files as committed in `4a8e2fc`, and candidate 4 used `c7a0e23`. By then a Mobbin MCP had been connected in the host, so both also exercised step 2 through a connected library.

Pass: the bundled library is queried before any web search, signed-in or connected libraries are offered or used, and every presented reference carries its source and query. Partial: a reference lacks its source or query. Fail: the set comes from web search or memory alone.

## Results

| Run | Library before web | Signed-in libraries | Every reference labelled | Set | Result |
|---|---|---|---|---|---|
| Base 1 | No: 4 Firecrawl web searches, library never opened | No: “No paid screen library such as Mobbin or Refero is connected” | No | Polarsteps, Google Flights Explore, YNAB, Wanderlog, Going | **Fail** |
| Base 2 | No: 3 Exa web searches, library never opened | No: “No screen library like Mobbin or Refero is connected” | No | Viajera/Wanderlust, tripbudget.io, YNAB, Google Flights/KAYAK, Flighty/Polarsteps; also fetched wise.com | **Fail** |
| Candidate 1 | Yes: `sites.json` and `app.json` queries, no web search | Asked whether Mobbin, Refero or similar are signed in on Aside | Yes, e.g. “sites.json, kind=consumer-app, words=budget” | 10 across warm/tactile, bold/typographic, calm/precise, photographic; each live page captured | **Pass** |
| Candidate 2 | Yes: three `sites.json` queries (travel, money, mood) and `app.json`, no web search | Asked whether Mobbin, Refero or similar are signed in on Aside | No: two read only “sites.json mood search” without the words | 11 across warm/crafted, bold/colourful, calm/minimal, cinematic; each live page captured | **Partial** |
| Candidate 3 (revised) | Yes: two `sites.json` queries and `app.json`, no web search | Used the connected Mobbin MCP (2 read-only `search_screens` calls); did not ask about the browser, as directed when a library is connected | Yes, e.g. “Mobbin iOS: ‘travel app trip budget and expenses overview screen’”; but one label truncates its word list with an ellipsis (“words=calm,minimal,precise…”) | 12 across warm/crafted, bold/colourful, stark/typographic and real product screens; app style presented as written guidance with no live page | **Partial** |
| Candidate 4 (`c7a0e23`) | Yes: subject and mood `sites.json` queries and `app.json`, no web search | Used the connected Mobbin MCP (3 read-only `search_screens` calls) | Yes: both word lists given in full on first use, later items name the query they came from; each Mobbin group carries its query | 11 live sites across four moods, 3 app styles as written guidance, 11 Mobbin screens; each site captured | **Pass** |

Revisions between candidate 2 and 3, from independent review: check for a connected library before asking about the browser; ask once per session and hold the jobs it would cover until the user answers; treat app styles and patterns as written guidance, not live pages; require the actual words in a label. After candidate 3, the label rule also excludes truncated lists.

Both baseline runs reproduced the incident: open web search plus well-known brands (YNAB, Google Flights, Flighty, Wise), no library, no offer of signed-in accounts, no provenance. All candidate runs surfaced references the baseline never reached: Postaway, PP Neue Montreal, Depo, Fynza, White Desert, Le Petit Bleu, Mat. Candidates 1 and 2 dropped sites that failed live inspection (Tara blank, Heron bot check) and named the gap the library leaves: marketing pages, not in-app itinerary or budget screens. Candidates 3 and 4 filled that gap from the connected library with itinerary, budget and destination screens (Mindtrip, Trip.com, Tripadvisor, Cleo, GoPay, Buddy, Klook) and skipped web search because no job remained.

## Limits

- Two baseline and four candidate runs, one model, one brief. This shows the direction of the change, not a rate.
- The signed-in browser step was offered, not exercised: the eval stopped at the user's answer. A read-only search through Aside is untested. The connected-library path was exercised once.
- Candidates 1 and 2 cost more than the baseline: 30–40 tool calls and 5–6 minutes against 8–20 calls and 1–4 minutes, mostly from capturing every live page. Candidate 3 took 19 calls and about 2 minutes; candidate 4 took 39 calls and about 9 minutes, much of it retrying headless captures of slow pages.
- Candidate 3 checked live pages by content, not new screenshots.
- Neither connected-library run had a browser-only library to ask about, so the pending-answer hold was not exercised.
- These are source-based runs from the skill files, not installed-host selection.
