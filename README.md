<picture>
  <source media="(prefers-color-scheme: dark)" srcset="dist/art/specimen-dark.svg">
  <img src="dist/art/specimen.svg" alt="Four marks in a row: horizontal bars, a faceted cell, three curved lines, a crystal hexagon." width="100%">
</picture>

# krystall

The visual identity shared by four GitHub accounts — [makriq](https://github.com/makriq),
[makriq-org](https://github.com/makriq-org), [makriq-fun](https://github.com/makriq-fun),
[makriq-nix](https://github.com/makriq-nix) — and the generator that produces
every part of it.

One palette, one grid, three line weights, four generative structures. Nothing
here is a vector illustration: every plate and every mark is computed from the
system's own parameters, deterministically, in a few hundred lines of Python
with no dependencies beyond the standard library.

## The system

**Colour.** Nine steps from polar night to snow. Plates use two of them at a
time and one accent per profile, within the blue family.

| step | value | used for |
|:--|:--|:--|
| night | `#0A1622` | avatar plates, dark field |
| abyss | `#12293B` | ink on light field |
| fjord | `#1B4157` | mass on light field |
| steel | `#2E6279` | mass on dark field, mid tints |
| glacier | `#5B8CA4` | second accent tone |
| frost | `#9FBCC9` | lines on dark field |
| mist | `#CDDEE4` | pale cell tints |
| snow | `#EEF5F7` | ink on dark field |
| paper | `#FFFFFF` | light field |

`config/palette.toml` is the source of truth; the table above is only a reading
of it. Semantic tokens (`field`, `ink`, `line`, `mass`, `mass_ink`, …) resolve
against the ramp for the light and dark themes, so no drawing ever names a
colour directly.

**Type.** The profiles use GitHub's own typography: body text, headings and
tables are real text, never baked into an image. That is a decision, not an
omission — it keeps every word selectable, searchable, translatable and legible
at any zoom, and it leaves the artwork free to be purely graphic.

**Composition.** Every plate is built from the same three parts: a flat **mass**
cut by one edge; a **structure** computed by that profile's algorithm, drawn
through the mass rather than beside it; and exactly one **accent** element. One
mass, one system of lines, one accent. Where the mass sits differs by plate — a
band under a horizon, a strip at the left edge, a two-thirds wedge, or, for the
crystal, the solid itself.

## The four profiles

| | plate | structure | mark |
|:--|:--|:--|:--|
| makriq | 01 | contour strata under a single horizon, with ice lenses that lift the layers above them | three beds |
| makriq-org | 02 | Voronoi polygons over jittered triangular sites, one network across two grounds | three cells |
| makriq-fun | 03 | streamlines of a curl-noise field with a prevailing drift, clipped exactly at the mass | three paths |
| makriq-nix | 04 | hexagon subdivided into six, then four, flat tints by radius and parity | six facets |

## Build

```
nix develop          # python, playwright, librsvg, chromium
nix run .#build      # regenerate dist/: plates, marks, avatars, READMEs, previews
nix run .#preview    # rebuild and serve the contact sheet on :8788
nix run .#shots      # screenshot the sheets with headless Chromium
nix run .#sync       # write the READMEs and assets into the four profile repositories
```

The build is deterministic: the same palette, the same profile parameters and
the same seeds produce byte-identical SVGs. There is no network access and no
image service involved.

## Layout

```
config/     palette.toml, profiles.toml      the whole identity is configured here
templates/  one Markdown file per profile   the words
src/krystall/
  config.py     load the configuration
  geom.py       clipping, Voronoi, polyline and hexagon geometry
  noise.py      gradient noise on a lattice
  structures.py strata, polygons, streamlines, hexaflake, facets
  fields.py     the four plates: mass, structure, accent
  marks.py      the four marks and the avatars
  readme.py     template plus banner, per profile
  build.py      the CLI
dist/       generated: art/, avatars/, profiles/, preview/
docs/       design notes, exploration record, preserved previous artwork
```

## Changing it

- **Recolour everything**: edit `config/palette.toml`. Every plate, mark and
  avatar follows; nothing else needs to know.
- **Retune one profile**: edit its block in `config/profiles.toml` — accent,
  plate algorithm, mark, seed, copy.
- **Change a season**: the identity is winter by construction, but the seasonal
  layer is one file. Add a second palette block (summer, say), point the themes
  at it, and the same structures come out in warm values.
- **Change the words**: `templates/<profile>.md`.

## Publishing

`nix run .#sync` copies `dist/profiles/<slug>/` into the four repositories and
pushes only when something changed: `README.md` and `assets/` for the user's
profile repository, `profile/README.md` and `profile/assets/` inside each
organisation's `.github` repository, where GitHub looks for it. The four READMEs
are generated, never edited in place, so there is one source of truth.

Avatars are the one manual step: GitHub exposes no API for them, for users or
for organisations. `dist/avatars/` holds the four 512 px PNGs; the previous
avatars are preserved in `docs/legacy/avatars/`, together with the
`makriq-org` profile text as it was before this system replaced it.

To apply one: **Settings → Public profile → Profile picture → Upload**, or for an
organisation **Settings → Profile → Upload new picture**, and choose the file
from `dist/avatars/<account>.png`.

## Licence

MIT, for the code and for the artwork it generates.
