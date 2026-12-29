# Slice execution

## Establish the contract

Read the whole target issue or request, its parent spec, project instructions, and affected code. If the target is a GitHub issue, load it with `gh issue view <number-or-url> --json number,title,body,state,labels,url` using the exact repository; prefer the most efficient supported GitHub capability for issue reading. State the observable completion conditions and, for each, the independent check that will prove it; this is the proof plan `SKILL.md` asks for. If behavior is unresolved, return to `grill-with-docs` (as an Engineer, [escalate](escalation.md) instead); if the request is clear but technically incomplete, investigate and make routine implementation choices.

When the work comes from more than one source (ticket, spec, screenshots, `DESIGN.md`), list where they disagree before editing. Settle routine differences and say how; treat a consequential one as unresolved behavior.

Inspect existing patterns at the entry point, boundary, data owner, and tests. Check current repository status and preserve unrelated changes. Identify the smallest coherent diff that delivers the requested behavior through every necessary layer.

Before introducing a helper, component, service or dependency, search the affected area and likely shared modules for an existing implementation. Check suitable project utilities and installed dependencies, then standard-library or platform features, before writing new code. Choose what satisfies the full behaviour and the project's conventions with the least maintenance burden. A shorter option that loses required semantics, safety, accessibility or approved design is not equivalent. Keep the search proportional to the change; do not map the whole repository for a local edit.

## Implement in proving increments

Order work so each increment reduces uncertainty or unlocks an observable check. Update contracts and callers together. Keep domain rules in their real owner and validate untrusted data at boundaries. Treat migrations, permissions, errors, retries, and cleanup as part of the behavior when relevant. Match every exact field name, format, signature, and edge case stated in the spec.

For a migration, work in stages, each with a check and a way back. Remove the old path only once nothing uses it. A question about compatibility doesn't authorize starting one. For speed or cost work, measure before and after under the same conditions, change one thing at a time, and keep only clear gains.

Run the narrowest meaningful check after each risky increment. Diagnose failures rather than weakening assertions or adding guards that conceal the cause. Re-read the diff during implementation to catch scope drift and accidental edits.

Do not create broad abstractions for one local use, rewrite neighboring code for aesthetic consistency, add speculative helper or alias files without a real consumer, or search externally for pre-built solutions to the task without a request (checking official API or dependency documentation when verifying behaviour stays fine).

## Prove and report

Run the project's full check and the real acceptance surface once, when the slice is finished. A check that already passed on the same inputs counts; don't run it again. Inspect generated files, migrations, rendered UI, API responses, or CLI output rather than relying on exit codes alone. Use `verify` for the final behavioral proof.

Report the resulting behavior, consequential decisions, checks and observed results, and any limitation. Do not claim completion for a skipped or inaccessible acceptance surface.
