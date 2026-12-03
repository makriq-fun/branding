"""Marks: four logos and four avatars.

Each mark is one construction — a flat-top hexagon on a 64 x 64 grid — cut by
the rule that defines its profile: strata, cells, flow, facets. The hexagon is
the family; the cut is the individual. No text, no gradients, no effects, so a
mark survives at 24 px and on either background.

Avatars place the mark on a polar-night plate at 512 px. GitHub crops avatars to
a circle, so every mark stays inside the inscribed circle of the grid.
"""

from __future__ import annotations

import math

from .config import Profile, Theme
from .geom import Point, clip_polyline_to_polygon, clip_to_polygon, hexagon, segment_in_polygon
from .noise import fbm
from .rng import Rng
from .svg import Doc, Group

GRID = 64.0
CENTRE = (GRID / 2, GRID / 2)
RADIUS = 26.5


def _hex() -> list[Point]:
    return hexagon(CENTRE, RADIUS, phase=math.pi / 6)


def _clip(points: list[Point]) -> list[Point]:
    return clip_to_polygon(points, _hex())


# ---------------------------------------------------------------------------
# four cuts
# ---------------------------------------------------------------------------


def _strata(group: Group, strong: str, mid: str, soft: str, accent: str, seed: str) -> None:
    """Three beds of equal weight, clipped by the hexagon: calm and unmistakable."""
    for index, (y, thickness, colour) in enumerate(
        ((13.5, 7.5, strong), (25.0, 7.5, accent), (36.5, 7.5, mid))
    ):
        band = [(-2, y), (GRID + 2, y), (GRID + 2, y + thickness), (-2, y + thickness)]
        clipped = _clip(band)
        if len(clipped) > 2:
            group.poly(clipped, colour, 1.0)


def _cells(group: Group, strong: str, mid: str, soft: str, accent: str, seed: str) -> None:
    """Three cells meeting off centre: radial, like a section through a crystal."""
    outline = _hex()
    focus = (CENTRE[0] + 4.0, CENTRE[1] - 3.0)
    angles = [math.radians(a) for a in (12.0, 132.0, 252.0)]
    rim: list[Point] = []
    for angle in angles:
        hit = segment_in_polygon(focus, (math.cos(angle), math.sin(angle)), outline)
        if hit:
            rim.append(hit[1])
    colours = (strong, mid, accent)
    group.poly(outline, mid, 1.0)
    if len(rim) == 3:
        for index in range(3):
            group.poly([focus, rim[index], rim[(index + 1) % 3]], colours[index], 1.0)


def _flow(group: Group, strong: str, mid: str, soft: str, accent: str, seed: str) -> None:
    """Three heavy paths of the curl field: diagonal movement, nothing else."""
    for index, (offset, weight, colour) in enumerate(
        ((14.0, 6.5, strong), (27.0, 5.0, accent), (40.0, 6.5, mid))
    ):
        points = [(-4.0, offset)]
        x, y = -4.0, offset
        while x < GRID + 4:
            slope = 0.26 * math.sin(x / 15.0 + 0.8) + 0.06
            x += 1.4
            y += slope * 1.4
            points.append((x, y))
        for run in clip_polyline_to_polygon(points, _hex()):
            group.polyline(run, colour, weight, 1.0)


def _facets(group: Group, strong: str, mid: str, soft: str, accent: str, seed: str) -> None:
    """Six triangles, alternating values, one accent: the crystal, bold."""
    vertices = _hex()
    for index in range(6):
        triangle = [CENTRE, vertices[index], vertices[(index + 1) % 6]]
        colour = accent if index == 1 else (strong if index % 2 else mid)
        group.poly(triangle, colour, 1.0)


CUTS = {
    "strata": _strata,
    "cells": _cells,
    "flow": _flow,
    "facets": _facets,
}


# ---------------------------------------------------------------------------
# documents
# ---------------------------------------------------------------------------


def mark_svg(profile: Profile, theme: Theme, size: float = GRID) -> str:
    """Transparent mark. Two variants, one per GitHub appearance."""
    doc = Doc(size, size)
    CUTS[profile.mark](
        doc.group("mark"),
        strong=theme.ink,
        mid=theme.mid,
        soft=theme.ramp.glacier,
        accent=profile.accent,
        seed=profile.seed,
    )
    return doc.render()


def avatar_svg(profile: Profile, theme: Theme, size: float = 512.0) -> str:
    """The mark on a polar-night plate, safe inside GitHub's circular crop.

    The plate is always night and the mark always snow, in both appearances: an
    avatar is a square object with its own ground, so it does not follow the
    page. That is what makes four avatars read as a set in a list of accounts.
    """
    doc = Doc(size, size, background=theme.ramp.night)
    group = doc.group("avatar")
    inset = size * 0.085
    scale = (size - inset * 2) / GRID
    group.raw(f'<g transform="translate({inset:.2f} {inset:.2f}) scale({scale:.4f})">')
    CUTS[profile.mark](
        group,
        strong=theme.ramp.snow,
        mid=theme.ramp.frost,
        soft=theme.ramp.steel,
        accent=profile.accent,
        seed=profile.seed,
    )
    group.raw("</g>")
    return doc.render()
