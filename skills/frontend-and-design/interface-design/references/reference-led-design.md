# Reference-led Design

References supply taste, product precedent, and concrete constraints. They do not replace reasoning about the user journey.

## Establish the reference set

Use the existing product as a reference for a small consistency change. For a substantial new surface or redesign with an open direction, use external references before fixing it. Reuse the recorded references when the direction is already approved; seek more only for a remaining decision. Ask first if the user has links, screenshots or other references they want to share. If they have already answered or asked you to proceed, use that answer. Review any examples they share before searching, then find precedents that complement them or test a meaningful alternative. Every reference review searches Mobbin, whether or not the user supplied examples. If the user has none to share now, start the search from the product job and constraints, in the [search order](reference-sources.md#search-order), and narrow its broad first round to a small set with distinct jobs:

- a product or flow reference for information architecture and interaction;
- one or more visual references for hierarchy, density, typography, colour, and surfaces;
- component or motion references for details that materially shape the experience.

For each reference, state its role, what it contributes, why it fits this product, and what must not be carried over. Label each reference with the source and query that found it, whether a bundled library, connected or signed-in library, web search or the user. If supplied references conflict, identify the conflict and propose which quality should govern. Do not average incompatible styles into a generic result.

## Review references before proposing directions

Show the relevant screen, section or interaction where possible, with a source link and a short explanation of what it could contribute. Flag access limits and use an inspectable alternative where possible. Ask what the user would keep or leave behind.

Translate reactions into concrete qualities and check your interpretation with the user. For example, “calm” might mean generous space between groups while rows stay dense, or it might mean fewer actions compete for attention. Point to the part of the example that supports your interpretation. If the user names the specific quality and its role, carry it forward. If a broad reaction leaves more than one plausible interpretation, ask a focused follow-up and wait for the answer before proposing directions. Carry the agreed qualities and any exclusions into the direction work.

## Extract transferable design decisions

For each useful reference, record the transferable decisions:

- content priority and reading path;
- page geometry, grid, rhythm, and density;
- typography roles and contrast;
- colour roles rather than isolated hex values;
- component anatomy, state changes, and interaction feedback;
- imagery, icon, texture, border, shadow, and radius treatment;
- motion purpose and pacing;
- platform and accessibility assumptions.

Separate what is useful from what belongs to the source brand. Do not copy a whole screen, distinctive brand expression, proprietary asset, or unlicensed component implementation.

## Converge deliberately

When a consequential direction decision remains unresolved, turn the agreed qualities into a small set of coherent alternatives. Vary meaningful axes such as composition, density, typography, colour temperature, or signature interaction; do not ask for random alternatives. Compare each direction against the product job, references, constraints, states, and likely implementation cost, then converge with the user on one direction and record the rejected choices and anti-goals.

Choose a product-specific signature when it helps the product; deliberate restraint can also be the direction. Distinctiveness should come from the subject, content, and references rather than novelty for its own sake or familiar AI defaults.

## Design the product

Define the primary journey and the decision each screen supports. Include empty, loading, error, success, disabled, permission, destructive, and long-content states that the journey can reach. Specify responsive changes from content priority and available space, not by shrinking a desktop composition. Use realistic representative content and assets where they affect hierarchy or tone; placeholder copy and invented proof can conceal design problems.

Build with project-owned tokens and components. When adapting an external component, verify its license and fit, then integrate its behavior and styling into the local system rather than leaving a disconnected demo fragment.

## Compare the rendered result

Inspect the real interface at representative sizes. Compare it with the reference set on hierarchy, geometry, density, typography, colour, interaction, and craft. Diagnose the largest visible gap, revise a coherent layer, and inspect again. Preserve a written reference map or screenshots when another agent needs to continue the direction.
