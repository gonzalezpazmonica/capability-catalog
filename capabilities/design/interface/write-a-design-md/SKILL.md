---
name: write-a-design-md
description: "Writes or updates the DESIGN.md of the person's own product, the file that tells coding agents how its interface looks and why, in the open format of Google Labs, and checks it with that format's tool. Use it to record a product's design system for agents, draw one out of existing code, or keep it current (DESIGN.md, design tokens, Stitch)."
---

# Write a DESIGN.md

A `DESIGN.md` at the root of a project tells any agent how the interface looks and why. Values go in YAML tokens, which agents apply; reasons go in prose, which says when and where.

## 1. Whose design

The person's own product. A file that copies another company's look teaches agents to imitate it, and what they build from it can pass for that company's. If they admire a site, write down in their own words what they like about it, without its colours, typefaces or logo.

## 2. Where the values come from

| Situation | Source |
|---|---|
| The product exists | Its code: theme, CSS variables, Tailwind configuration, components. Record what the components use, not every value declared |
| There is a brand book | The book, and the code where they differ, marked as a difference |
| Nothing exists yet | The plan of `design-interface`, once the person approves it |

A value inferred rather than read is marked as inferred. A colour used once is not a token: ask before promoting it.

## 3. Write it

- Front matter with `version: alpha`, `name` and `description`, then the groups that exist: `colors`, `typography`, `rounded`, `spacing`, `motion`, `components`.
- Components point to tokens, as `{colors.primary}`, instead of repeating values, so a change happens in one place.
- Give a `primary` colour and the typography. Without them agents make up their own.
- Sections with `##`, in this order, leaving out what does not apply: Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Motion & Micro-interaction, Voice & Content Strategy, Components, Do's and Don'ts. A section left out on purpose goes in `omitted`, with its reason.
- Prose holds what values cannot say: which colour is rare, what never sits together, what the product never says. Do not repeat the values in it.
- An unknown section is allowed and kept. Two sections with the same name, or a group defined in the front matter and again in a block, make the file invalid.

## 4. Check it

`lint` before handing it over. It ends with 1 on an error, such as a reference that points nowhere, and warns about a component whose text and background have less than 4.5:1 contrast, a missing primary colour, colours no component uses and sections out of order. Read the warnings as well.

`diff` between the old file and the new one lists the tokens added, removed and changed: show it to whoever depends on the old one. `export` writes the same tokens for code, as W3C design tokens or a Tailwind theme, so that code and file do not drift apart; it does not lint, so lint first.

`npx` downloads the package the first time: that is an installation, so ask first.

## 5. Keep it alive

The file changes in the same commit as the design it describes. When the code and the file disagree, ask which one is right before changing either.
