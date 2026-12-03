# Design notes

Why the identity looks the way it does, and which constraints shaped it. Code
comments describe behaviour; this file describes intent.

## Direction

Swiss design, generative art, Nordic minimalism and northern winter — four
references that agree more than they disagree. The point of agreement is
*structure carried by space*: a grid you can feel, a lot of emptiness, one
strong gesture, and nothing decorative that is not doing work.

The winter part is deliberately structural rather than pictorial. No
snowflakes-with-a-smile, no festive anything. What reads as winter here:

- the palette, which is the colour of shade on snow at dusk;
- the geometry, which is hexagonal and 60-degree wherever it is regular;
- the motifs, which are real winter formations — strata in a snowpack, ice
  lenses, permafrost polygons, blowing snow, a faceted crystal;
- the density behaviour: fine engraving that thickens toward a mass, the way
  detail disappears into a drift.

## What each plate is

```
+--------------------------------------------------------------+
|  ----------------------------------------------------------  |  margin rule + scale
|                                                              |
|      MASS (flat, cut by one edge, bleeding off the sheet)    |
|   #########                                                  |
|   #########   STRUCTURE (the profile's algorithm)            |
|   #########   continues across the edge, inverts value       |
|   #########                                                  |
|                                                              |
|   [accent]                                                   |
+--------------------------------------------------------------+
```

The rule is that the structure has to cross the mass, not sit next to it. A
darker panel behind a drawing is a sticker; a drawing that continues through the
panel — and changes value where it crosses — is architecture. It also solves a
practical problem: a plate built as "a graphic on a white box" breaks on dark
themes, while one built from a mass and a field does not.

Where the mass sits differs by plate: a band under a horizon (01), a vertical
strip at the left edge (02), a two-thirds wedge (03), and — for 04 — the crystal
itself, which is solid enough to be the mass. One rule, four arrangements. That
is what stops the set from reading as four copies.

## The four structures

**01 · Strata** — a horizon curve `y = f(x)` and a sequence of offsets beneath
it. Layer thicknesses are drawn from the profile seed: `t_k = t_{k-1} + (a + b
· (t/reach)^2) · U(0.6, 1.4)`, which produces a geological rhythm rather than
even stripes. Ice lenses are Gaussian bumps that lift the contours above them,
damped with depth so a lens never lifts a line through the surface. Everything
is analytic: no simulation, no marching squares, no noise field to tune.

**02 · Polygons** — Voronoi by half-plane clipping over sites jittered from a
triangular lattice (`σ = 0.10·pitch`), with pitch growing to the right
(`p_k = p·(1 + g·x/w)`) so the survey recedes without perspective. Cells are
tinted in three flat steps from a smooth field, then one cell is called out and
tied to the margin scale. Voronoi is computed exactly — `O(n²)` half-plane
clips, which is the honest algorithm for a few hundred sites.

**03 · Flow** — streamlines of a divergence-free field: the curl of a noise
function plus a prevailing wind vector,
`v = (∂n/∂y + cos θ·s, -∂n/∂x + sin θ·s)`. Curl keeps neighbouring paths from
collapsing into each other; the constant turns closed cells into drift. Each
path is integrated with a fixed step and clipped against the mass with
Cyrus–Beck, so the drawing continues through the mass rather than restarting.

**04 · Facets** — a hexagon cut into six triangles, each cut into four,
recursively. Leaves are filled from three flat tints chosen by radius and by
subdivision parity: `v = 0.62·(r/R) + 0.3·parity + 0.18·hash`. Outlines are
drawn at every level with decaying weight (`1.5, 0.9, 0.5`), which is what makes
the recursion read as one solid instead of a texture. Two smaller crystals sit on
the same datum line: one geometry, three scales. A companion construction, the
hexaflake (`r_child = r/(1+√3)`, middle child dropped), is implemented in
`structures.py` and was used in an earlier iteration; at 860 px it read as lace,
so the faceted hexagon replaced it.

## The marks

One construction: a flat-top hexagon on a 64 × 64 grid. Each profile cuts it by
its own rule — three beds, three cells, three paths, six facets — at two to four
shapes per mark, no strokes thinner than 4/64, no text, no gradient.

That budget is what makes them survive at 24 px. The first attempts used
hairlines and six to eight elements; at small sizes they became grey mush. The
rule now: if an element disappears at 32 px, it was not carrying meaning.

Avatars are the marks on a polar-night plate at 512 px. The plate never follows
the page theme: an avatar is a square object with its own ground, and four
identical grounds are what make four accounts read as one family in a list.

## Type

There is no typography inside the SVG. This is the strongest opinion in the
system. GitHub renders README text with its own (excellent) type stack, at the
reader's zoom and font settings, selectable and searchable. Baking a wordmark
into an image would buy a little control and cost all of that — plus it would
turn every plate into the same "logo + wordmark" banner shape that every
generated profile uses.

So: the artwork is graphic, and the words are words. Hierarchy comes from
markdown structure — one H1, one short lede, one list per section, one
colophon — and from the plate above it.

## Themes

`config/palette.toml` defines `light` and `dark` token sets that are mirror
images: `field` swaps paper for night, `ink` swaps abyss for snow. `mass` and
`mass_ink` deliberately do **not** swap — a mass stays blue and its engraving
stays snow in both appearances, so the plates keep their material identity
instead of turning into negative images.

Each profile ships two SVGs and the README selects between them with `<picture>`
and `prefers-color-scheme`. The light file is the fallback, which is a light
plate on a light page — still legible, still the same drawing.

## Constraints that shaped the result

- GitHub strips inline `style`, so no typographic control beyond markdown; the
  layout has to work with default README CSS at 900 px and at 360 px.
- Images in READMEs go through camo, a caching proxy. Updating an asset under
  the same name can serve stale pixels briefly; the build writes whole files and
  the sync commits them, so a hard refresh settles it.
- No JavaScript in READMEs, so no interactivity, no animated anything.
- Avatars are cropped to a circle, which is why every mark stays inside the
  inscribed circle of its grid.
- GitHub has no API for avatars, so that one step stays manual by design.

## What was rejected, and why

See `docs/exploration.md`.
