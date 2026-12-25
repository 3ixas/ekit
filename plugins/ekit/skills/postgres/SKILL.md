---
name: postgres
description: Design and improve PostgreSQL schemas, queries, indexes, transactions, connections, row security, and migrations using workload evidence.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# Postgres

## Outcome

A correct data model and measured database behaviour for the actual access patterns.

## Method

Model invariants and access patterns; choose constraints and types; inspect query plans before indexing; preserve transaction boundaries; control connection pressure; make RLS and privilege assumptions explicit; use compatible migration stages; measure after changes.

Done when the affected invariants and actor permissions are checked, and query or migration changes have comparable before/after evidence or an explicit verification limit.

## Boundaries

Do not cargo-cult indexes or apply Supabase-specific behaviour to every PostgreSQL system.
