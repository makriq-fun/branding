# Exploration record

Three concepts were built and compared in the browser before the current one was
chosen. The screenshots are in `docs/exploration/`.

## A · Field

Full-bleed generative texture across the whole plate: contour strata, a Voronoi
mosaic, a moiré interference pattern, a hexaflake. Each plate was a different
algorithm at full width.

![Field concept](exploration/a-field.png)

Rejected. At 1200 × 320 the eye reads "texture", not "drawing": there is no
figure, no ground, no place to rest. It is also the look that generative-art
wallpaper has, which is precisely the thing to avoid. Individual plates were
handsome at native size and forgettable at README size.

## B · Mass and structure

The same four algorithms, re-composed: one flat mass cut by an edge, the
structure drawn across it. This is where the system found its grammar.

![Mass and structure](exploration/b-ground.png)

Kept, with corrections: the mass was too timid (a band at the bottom of a white
sheet), the strata were even stripes, the Voronoi cells were a regular honeycomb
and the moiré never resolved into a beat at display size.

## C · The current plates

Consequences of B, plate by plate:

- strata: layer thicknesses seeded per profile, not evenly spaced; lenses that
  lift the layers with depth damping;
- polygons: jittered sites with growing pitch, three flat tints, one callout;
- flow: replacing the moiré (which needed a larger pitch than a 320 px plate
  can give before it becomes visible banding) with curl-noise streamlines, which
  are legible at any scale;
- facets: replacing the hexaflake (which read as lace at README size) with a
  faceted hexagon: same hexagonal family, fewer, larger shapes.

![Current plates](exploration/c-plates.png)

## Marks

Three rounds:

1. hairline construction drawings inside a hexagon — died at 32 px;
2. six to eight flat elements — read as noise;
3. current: two to four shapes, minimum stroke 4/64, one accent.

![Marks](exploration/marks.png)

The specimen at the top of the repository README is the same four marks on one
sheet, which is also the fastest way to check that they still read as a family.
