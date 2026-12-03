"""Plate compositions: four plates from one press.

The grammar is shared by all four profiles:

  ground     one flat mass of colour, cut by a single edge, bleeding off at
             least one side of the plate;
  structure  one generative system, continuing across that edge and inverting
             value where it crosses, so the mass is part of the drawing rather
             than a backdrop;
  accent     exactly one element in the profile's own blue.

What differs: the structure (strata, polygons, streamlines, hexaflake), the
direction of the cut, and where the accent lands. Nothing else.
"""

from __future__ import annotations

import math

from .config import Config, Profile, Theme
from .geom import Point, centroid, clip_polyline_to_polygon, hexagon
from .noise import fbm
from .rng import Rng
from .structures import (
    facet_hexagon,
    band_polygon,
    hexaflake,
    jittered_lattice,
    lens,
    strata,
    streamline_paths,
    voronoi,
)
from .svg import Doc

HAIRLINE = 0.6
MEDIUM = 1.1
HEAVY = 2.4


def _doc(width: float, height: float, theme: Theme, comments: list[str]) -> Doc:
    doc = Doc(width, height, background=theme.field)
    doc.group("sheet", comments)
    return doc


# ---------------------------------------------------------------------------
# 01 makriq — strata
# ---------------------------------------------------------------------------


def strata_plate(profile: Profile, theme: Theme, width: float, height: float) -> str:
    """A snowpack cut open along the horizon.

    Later layers are thicker than early ones, and no two are the same: the
    sequence is drawn from the profile seed, not from a fixed table, but it is
    the same sequence every time. Density reads as depth, the surface stays the
    brightest line, and two ice lenses lift the layers above them.
    """
    doc = _doc(
        width,
        height,
        theme,
        [
            "makriq / plate 01 - strata",
            "horizon + 20 seeded layer depths; lens lift Gaussian, depth-damped",
        ],
    )

    def edge(x: float) -> float:
        return 112 + 8 * math.sin(x / 410) - 18 * (x / width)

    cut: list[Point] = [(x, edge(x)) for x in range(0, int(width) + 1, 10)]
    doc.group("ground").poly([(0, height), *cut, (width, height)], theme.mass, 1.0)

    rng = Rng(profile.seed, 101)
    reach = height - 106.0
    depths: list[float] = []
    depth = 3.0
    while depth < reach - 1:
        depths.append(depth)
        step = 14.0 + 44 * (depth / reach) ** 1.8
        depth += step * rng.uniform(0.62, 1.38)

    lens_spec = [(742.0, 10.0, 132.0), (1006.0, 7.0, 74.0)]
    strata(
        doc.group("strata"),
        width,
        height,
        edge,
        rows=len(depths),
        colour=theme.mass_ink,
        seed=profile.seed,
        salt="strata",
        depths=depths,
        weight_ratio=5,
        opacity_top=0.95,
        opacity_bottom=0.06,
        weight=0.9,
        heavy_weight=1.7,
        lenses=lens_spec,
    )

    marks = doc.group("lenses")
    for index, (cx, lift, sigma) in enumerate(lens_spec):
        cy = edge(cx) + 15 + lift * 0.5
        marks.poly(
            lens((cx, cy), sigma * 0.9, 4.4 + index * 1.0, tilt=-0.05 * index),
            profile.accent if index == 0 else theme.ramp.glacier,
            0.95 if index == 0 else 0.8,
        )

    return doc.render()


# ---------------------------------------------------------------------------
# 02 makriq-org — polygons
# ---------------------------------------------------------------------------


def cells_plate(profile: Profile, theme: Theme, width: float, height: float) -> str:
    """One polygon network across two grounds, opening toward the right.

    Under the mass the network survives as light hairlines; to the right the
    same cells carry three flat tints, and the pitch widens with distance, so
    the survey recedes without any perspective drawing. One cell is called
    out: filled, doubled inward, and tied to the margin scale.
    """
    doc = _doc(
        width,
        height,
        theme,
        [
            "makriq-org / plate 02 - polygon ground",
            "Voronoi by half-plane clipping; one network, two grounds",
        ],
    )
    band_x = 208.0
    top = 88.0
    sites = jittered_lattice(
        profile.seed, 56.0, width, height, top=top - 30, jitter=0.1, growth=0.7, salt=7
    )

    doc.group("ground").rect(0, 0, band_x, height, fill=theme.mass)

    right_region = [
        (band_x, top),
        (width + 40, top),
        (width + 40, height + 40),
        (band_x, height + 40),
    ]
    left_region = [
        (-40, top - 4),
        (band_x + 2, top - 4),
        (band_x + 2, height + 40),
        (-40, height + 40),
    ]

    steps = [(theme.pale, 1.0), (theme.soft, 0.8), (theme.mid, 0.45)]

    def fill_for(cell):
        cx, cy = centroid(cell)
        level = (cx - band_x) / (width - band_x) * 0.74 + (cy - top) / (height - top) * 0.26
        level += 0.13 * fbm(cx / 380, cy / 240, "tint")
        return steps[min(2, max(0, int(level * 3)))]

    body = doc.group("network")
    drawn = voronoi(
        body,
        sites,
        width,
        height,
        edge_colour=theme.ink,
        edge_opacity=0.24,
        fill_for=fill_for,
        region=right_region,
    )
    voronoi(
        body,
        sites,
        width,
        height,
        edge_colour=theme.mass_ink,
        edge_opacity=0.45,
        region=left_region,
    )

    accent = doc.group("accent")
    accent.rect(band_x - 3, 0, 3, height, fill=profile.accent)

    return doc.render()


# ---------------------------------------------------------------------------
# 03 makriq-fun — streamlines
# ---------------------------------------------------------------------------


def flow_plate(profile: Profile, theme: Theme, width: float, height: float) -> str:
    """Wind over snow, drawn as the streamlines of a divergence-free field.

    The field is the curl of a noise function plus one prevailing direction, so
    lines never converge: they drift past each other the way blowing snow does.
    A single mass interrupts them, and the same paths continue inside it in the
    mass colour, clipped exactly — the plate sits in front of the drawing.
    """
    doc = _doc(
        width,
        height,
        theme,
        [
            "makriq-fun / plate 03 - flow",
            "curl-noise streamlines with prevailing drift; exact clipping at the mass",
        ],
    )
    paths = streamline_paths(
        profile.seed,
        count=58,
        start_box=(-80, -40, width + 80, height + 40),
        steps=200,
        step_length=6.5,
        scale=330.0,
        drift=-0.11,
        drift_strength=0.62,
        salt=31,
    )

    rng = Rng(profile.seed, 32)
    field_group = doc.group("field")
    accent_index = 7
    for index, path in enumerate(paths):
        opacity = rng.uniform(0.22, 0.5)
        if index == accent_index:
            field_group.polyline(path, profile.accent, 1.7, 0.95)
        else:
            field_group.polyline(path, theme.line, 0.8, opacity)

    mass = [
        (width * 0.36, -40),
        (width + 40, -40),
        (width + 40, height + 40),
        (width * 0.29, height + 40),
    ]
    doc.group("ground").poly(mass, theme.mass, 1.0)

    inverted = doc.group("field-in-mass")
    for index, path in enumerate(paths):
        for run in clip_polyline_to_polygon(path, mass):
            opacity = rng.uniform(0.34, 0.68)
            colour = theme.mass_ink if index != accent_index else theme.ramp.snow
            inverted.polyline(run, colour, 0.9 if index != accent_index else 1.6, opacity)

    return doc.render()


# ---------------------------------------------------------------------------
# 04 makriq-nix — hexagonal recursion
# ---------------------------------------------------------------------------


def lattice_plate(profile: Profile, theme: Theme, width: float, height: float) -> str:
    """A faceted crystal: a hexagon cut into six triangles, each cut into four.

    Every leaf takes one of three flat tints chosen by radius and by the parity
    of the subdivision, which makes a solid out of facets instead of a gradient.
    Outlines at each level carry the construction. The mass crosses the crystal
    and the facets reverse value there, so the band is cut by the same geometry
    that it interrupts.
    """
    doc = _doc(
        width,
        height,
        theme,
        [
            "makriq-nix / plate 04 - facets",
            "hexagon -> 6 triangles -> 4 -> 4; flat tints by radius and parity",
        ],
    )
    datum = doc.group("datum")
    datum.line((0, height * 0.5), (width, height * 0.5), theme.line, HAIRLINE, 0.35)

    centre = (width * 0.28, height * 0.5)
    radius = 158.0
    accents = (centre[0] + radius * 0.34, centre[1])

    field_tints = [theme.ink, theme.mid, theme.soft]
    band_tints = [theme.ramp.snow, theme.ramp.frost, theme.ramp.glacier]

    def draw(group, tints, outline_colour, clip, weights):
        facet_hexagon(
            group,
            centre,
            radius,
            1,
            tints=tints,
            outline=outline_colour,
            accent=profile.accent,
            accent_at=accents,
            clip=clip,
            fill_opacity=0.96,
            level_weights=weights,
            outline_opacity=0.5,
            seed=profile.seed,
        )

    draw(doc.group("facets"), field_tints, theme.ink, None, (1.5, 0.9, 0.5))

    echoes = doc.group("echoes")
    for cx, cy, r in [
        (width * 0.66, height * 0.52, 36.0),
        (width * 0.82, height * 0.48, 20.0),
    ]:
        facet_hexagon(
            echoes,
            (cx, cy),
            r,
            1,
            tints=field_tints,
            outline=theme.ink,
            accent=profile.accent,
            accent_at=(cx, cy - r * 0.5),
            fill_opacity=0.94,
            level_weights=(1.1, 0.6),
            outline_opacity=0.5,
            seed=profile.seed,
        )

    return doc.render()


PLATES = {
    "contour": strata_plate,
    "cells": cells_plate,
    "flow": flow_plate,
    "lattice": lattice_plate,
}


def render_plate(profile: Profile, theme: Theme, config: Config) -> str:
    width = float(config.meta.get("plate_width", 1200))
    height = float(config.meta.get("plate_height", 320))
    return PLATES[profile.plate](profile, theme, width, height)
def specimen_svg(config, theme, width: float = 1200.0, height: float = 260.0) -> str:
    """A cover sheet: the four marks in a row, one rule between each.

    This is the plate for the design-system repository itself: no text, no
    banner, just the four marks at the size they are drawn, on the field.
    """
    from .marks import CUTS

    doc = Doc(width, height, background=theme.field)
    doc.group("sheet")
    column = width / 4
    rule = doc.group("rules")
    for index in range(1, 4):
        x = column * index
        rule.line((x, height * 0.18), (x, height * 0.82), theme.line, HAIRLINE, 0.28)

    marks = doc.group("marks")
    size = min(column, height) * 0.46
    for index, profile in enumerate(config.profiles):
        cx = column * (index + 0.5)
        cy = height * 0.5
        marks.raw(
            f'<g transform="translate({cx - size / 2:.2f} {cy - size / 2:.2f}) '
            f'scale({size / 64:.4f})">'
        )
        CUTS[profile.mark](
            marks,
            strong=theme.ink,
            mid=theme.mid,
            soft=theme.ramp.glacier,
            accent=profile.accent,
            seed=profile.seed,
        )
        marks.raw("</g>")
    return doc.render()

