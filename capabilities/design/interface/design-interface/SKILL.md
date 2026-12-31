---
name: design-interface
description: "Designs or improves an interface with a visual direction chosen for that request, avoiding the generic look, and checks it on screen. Use it for pages, applications, components or redesigns (UI, frontend, landing page, UX, CSS)."
---

# Design interfaces with a point of view

The request rules. If it asks for a style, follow it even if you find it overused. Your own judgement applies where the request leaves room.

## 1. Recognise the kind of surface

| The person comes to… | Prioritise |
|---|---|
| Decide (home page, pricing) | One dominant idea and a clear next step |
| Work (application, dashboard) | Fast reading, consistency and known patterns |
| Understand (documentation) | Structure and reading typography |
| Experience something (portfolio, showcase) | The work in front and the interface behind |

**Improving** keeps identity, copy and behaviour. **Redesigning** keeps content and function, and replaces the look. Settle which one it is.

How much to change comes from an audit of the screen. Signs of the generic look across colour, type, icons and copy call for all of this method. A designed screen with a few signs left gets only those fixed, keeping its brand, palette and layout; bigger ideas go to the report as suggestions. A screen with none is reported as such, with two or three small refinements at most. A good screen is not changed to make it different.

## 2. Write a short plan before the code

- **Subject:** which objects, materials, language or gestures belong to the world of this request.
- **Character:** two or three concrete words. Clean, modern, sleek, minimal and premium describe every template.
- **Colour:** four to six values with their role.
- **Typography:** one or two families, scale and weights.
- **Composition:** one sentence per area.
- **Moments:** one or two places that carry rich colour and detail, such as a chart or an object from that world. The chrome around them stays quiet.
- **Own trait:** one thing only this interface would have.

Read it and ask whether it would serve another client equally well. If so, change it. Then show it, with what the audit found, and wait for the answer before editing: a change of direction later means redoing everything. Go straight on only if the person said so.

## 3. What gives away an automatic page

Cream background with serif and terracotta accent. Black with one acid colour. Purple gradient. Identical cards with the same shadow. Three columns of icon, title and text. Glows, gradient text and things that pulse without being live. Greetings and exclamation marks in headlines. A capitals label above every title. Numbering 01, 02, 03 with no sequence. A single word of the headline in italics or another colour. Everything sliding up on scroll. Emojis as icons. Invented figures and testimonials.

None is forbidden. The fault is choosing them by inertia.

## 4. Build

- Reuse the project's components and variables, and its `DESIGN.md` if it has one. Once a new direction is approved and the work goes on, record it with `write-a-design-md`.
- A screen in Arabic, Persian, Urdu or Hebrew, or in Chinese, Japanese or Korean, follows the rules of its script first: direction, digits, line breaks and typefaces drawn for it. `heydamir-unslop` has them.
- Real content, or marked as an example. No fictitious customers or data that look true.
- Design the states: empty, loading, error, long text, one item and a thousand.
- Buttons say what they do. Errors say what happened and how to get out.
- Motion answers an action or guides the eye once. Respect `prefers-reduced-motion`.
- Keyboard, visible focus, contrast, labels and touch size from the start.

Work in passes over the whole screen, each finished before the next: spacing, colour, icons, copy, type, layout, details, visuals, motion. Copy goes before type and layout, because the length of a headline decides its size and place. Visuals and motion go last, to fit a screen that already works without them.

## 5. Look at the result

Take screenshots on mobile and desktop. Check overflow, alignment, hierarchy when squinting and a clean console. Use the main action with mouse and keyboard. Point out the weakest part and fix it before delivering. If you cannot see it, say so.
