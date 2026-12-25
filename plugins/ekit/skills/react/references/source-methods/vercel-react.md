# React and Next.js performance rules

One-line rules from Vercel's `react-best-practices` skill, grouped by its impact ratings. Each line stands alone; the upstream examples aren't bundled. Check a rule against the installed versions, and measure before applying a performance rule.

## Eliminating Waterfalls (CRITICAL)

- Check cheap sync conditions before awaiting flags or remote values
- Move await into branches where actually used
- Use Promise.all() for independent operations
- Use better-all for partial dependencies
- Start promises early, await late in API routes
- Use Suspense to stream content

## Bundle Size Optimization (CRITICAL)

- Import directly, avoid barrel files
- Prefer statically analyzable import and file-system paths to avoid broad bundles and traces
- Use next/dynamic for heavy components
- Load analytics/logging after hydration
- Load modules only when feature is activated
- Preload on hover/focus for perceived speed

## Server-Side Performance (HIGH)

- Authenticate server actions like API routes
- Use React.cache() for per-request deduplication
- Use LRU cache for cross-request caching
- Avoid duplicate serialization in RSC props
- Hoist static I/O (fonts, logos) to module level
- Avoid module-level mutable request state in RSC/SSR
- Minimize data passed to client components
- Restructure components to parallelize fetches
- Chain nested fetches per item in Promise.all
- Use after() for non-blocking operations

## Client-Side Data Fetching (MEDIUM-HIGH)

- Use SWR for automatic request deduplication
- Deduplicate global event listeners
- Use passive listeners for scroll
- Version and minimize localStorage data

## Re-render Optimization (MEDIUM)

- Don't subscribe to state only used in callbacks
- Extract expensive work into memoized components
- Hoist default non-primitive props
- Use primitive dependencies in effects
- Subscribe to derived booleans, not raw values
- Derive state during render, not effects
- Use functional setState for stable callbacks
- Pass function to useState for expensive values
- Avoid memo for simple primitives
- Split hooks with independent dependencies
- Put interaction logic in event handlers
- Use startTransition for non-urgent updates
- Defer expensive renders to keep input responsive
- Use refs for transient frequent values
- Don't define components inside components

## Rendering Performance (MEDIUM)

- Animate div wrapper, not SVG element
- Use content-visibility for long lists
- Extract static JSX outside components
- Reduce SVG coordinate precision
- Use inline script for client-only data
- Suppress expected mismatches
- Use Activity component for show/hide
- Use a ternary, not &&, when the condition can be 0, NaN or another falsy value that renders
- Prefer useTransition for loading state
- Use React DOM resource hints for preloading
- Use defer or async on script tags

## JavaScript Performance (LOW-MEDIUM)

- Don't interleave style writes with layout reads; batch the writes, for example with a class
- Build Map for repeated lookups
- Cache object properties in loops
- Cache function results in module-level Map
- Cache localStorage/sessionStorage reads
- Combine multiple filter/map into one loop
- Check array length before expensive comparison
- Return early from functions
- Hoist RegExp creation outside loops
- Use loop for min/max instead of sort
- Use Set/Map for O(1) lookups
- Use toSorted() for immutability
- Use flatMap to map and filter in one pass
- Defer non-critical work to browser idle time

## Advanced Patterns (LOW)

- Don't put `useEffectEvent` results in effect deps
- Store event handlers in refs
- Initialize app once per app load
- Use useEffectEvent to read the latest values in an effect without re-running it
