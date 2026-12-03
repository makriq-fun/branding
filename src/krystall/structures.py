"""The four generative structures, independent of any composition.

Each function draws inside a convex region and takes its colours from the
caller, so a plate is an arrangement of structure, ground and accent rather than
a hard-coded background image. That separation is what lets one palette change
recolour every profile and lets a plate be re-composed without new maths.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

from .geom import (
    Point,
    Polygon,
    clip_to_polygon,
    centroid,
    hexagon,
    polygon_area,
    rotate,
    scale,
    segment_in_polygon,
    voronoi_cells,
)
from .noise import fbm
from .rng import Rng, hash01
from .svg import Group, num


# ---------------------------------------------------------------------------
# contour strata
# ---------------------------------------------------------------------------


def strata(
    group: Group,
    width: float,
    height: float,
    edge: Callable[[float], float],
    *,
    rows: int,
    colour: str,
    seed: str,
    salt: str = "strata",
    gap_open: float = 30.0,
    power: float = 1.5,
    weight_ratio: int = 10,
    opacity_top: float = 0.7,
    opacity_bottom: float = 0.28,
    weight: float = 0.6,
    heavy_weight: float = 1.1,
    lenses: Sequence[tuple[float, float, float]] = (),
    step: float = 12.0,
    depths: Sequence[float] | None = None,
) -> None:
    """Offset contours below an edge curve.

    The spacing grows with depth by \`power\`, so density itself reads as
    distance. Lenses are (centre-x, lift, sigma) triples; a Gaussian above each
    one bends the contours around a buried body.
    """
    rng = Rng(seed, 11)

    def lift(x: float, depth: float) -> float:
        total = 0.0
        damping = depth / (depth + 12.0)  # a lens lifts the lines just above it
        for cx, amplitude, sigma in lenses:
            total += (
                amplitude
                * math.exp(-((x - cx) ** 2) / (2 * sigma**2))
                * math.exp(-depth / 70)
                * damping
            )
        return total

    schedule = (
        list(depths)
        if depths is not None
        else [4 + (height - 26) * ((i / max(1, rows - 1)) ** power) for i in range(rows)]
    )
    for index, depth in enumerate(schedule):
        t = index / max(1, len(schedule) - 1)
        phase = rng.uniform(0, math.tau)
        amplitude = 1.0 + 4.6 * t
        points: list[Point] = []
        for x in range(-10, int(width) + 18, int(step)):
            y = (
                edge(x)
                + depth
                - lift(x, depth)
                + amplitude * math.sin(x / 340 + phase)
                + 1.3 * fbm(x / 210, depth * 0.5, salt)
            )
            points.append((x, y))
        is_heavy = index % weight_ratio == 0
        opacity = opacity_top + (opacity_bottom - opacity_top) * t
        group.polyline(points, colour, heavy_weight if is_heavy else weight, opacity)


# ---------------------------------------------------------------------------
# voronoi polygons
# ---------------------------------------------------------------------------


def jittered_lattice(
    seed: str,
    spacing: float,
    width: float,
    height: float,
    *,
    top: float = 0.0,
    jitter: float = 0.09,
    growth: float = 0.0,
    salt: int = 3,
) -> list[Point]:
    """Sites on a triangular lattice, nudged just enough to break the grid.

    `growth` widens the pitch across the plate, so cells open up toward the
    right the way a survey zooms out; at zero the lattice stays even.
    """
    rng = Rng(seed, salt)
    row_height = spacing * math.sqrt(3) / 2
    sites: list[Point] = []
    row = 0
    y = top - row_height
    while y < height + spacing:
        offset = (row % 2) * spacing / 2
        x = -spacing + offset
        while x < width + spacing * 2:
            local = spacing * (1 + growth * max(0.0, x / width))
            x += local
            sites.append((x + rng.normal(0, local * jitter), y + rng.normal(0, local * jitter)))
        y += row_height * (1 + growth * 0.2)
        row += 1
    return sites


def streamline_paths(
    seed: str,
    *,
    count: int,
    start_box: tuple[float, float, float, float],
    steps: int,
    step_length: float,
    scale: float = 320.0,
    drift: float = 0.0,
    drift_strength: float = 1.0,
    salt: int = 21,
) -> list[list[Point]]:
    """Integrate a curl-noise field and return the paths, not the drawing."""
    rng = Rng(seed, salt)
    x0, y0, x1, y1 = start_box
    paths: list[list[Point]] = []
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        points: list[Point] = [(x, y)]
        for _ in range(steps):
            angle = _curl_angle(x, y, scale, seed, drift, drift_strength)
            x += math.cos(angle) * step_length
            y += math.sin(angle) * step_length
            points.append((x, y))
        if len(points) > 6:
            paths.append(points)
    return paths


def streamlines(
    group: Group,
    seed: str,
    *,
    count: int,
    start_box: tuple[float, float, float, float],
    steps: int,
    step_length: float,
    colour: str,
    weight: float,
    opacity_range: tuple[float, float],
    scale: float = 320.0,
    drift: float = 0.0,
    salt: int = 21,
) -> int:
    """Integrate a curl-noise field and draw the paths.

    The field is the curl of a scalar noise, which makes it divergence-free:
    the lines never converge or pile up, they drift past each other like snow
    on wind. Each path is drawn once, so long curves cost what they look like.
    """
    rng = Rng(seed, salt)
    x0, y0, x1, y1 = start_box
    drawn = 0
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        opacity = rng.uniform(*opacity_range)
        points: list[Point] = [(x, y)]
        for _ in range(steps):
            angle = _curl_angle(x, y, scale, seed, drift)
            x += math.cos(angle) * step_length
            y += math.sin(angle) * step_length
            points.append((x, y))
            if x < -60 or x > 1260 or y < -60 or y > 380:
                break
        if len(points) > 6:
            group.polyline(points, colour, weight, opacity)
            drawn += 1
    return drawn


def _curl_angle(
    x: float,
    y: float,
    scale: float,
    seed: str,
    drift: float,
    drift_strength: float = 1.0,
) -> float:
    """Direction of curl(noise) plus a prevailing wind.

    The curl of a scalar field is divergence-free, so neighbouring lines never
    collapse into each other; adding a constant vector turns closed cells into
    one-directional drift, which is what wind over snow looks like.
    """
    e = 1.5
    dx = (
        fbm((x + e) / scale, y / scale, seed, octaves=3)
        - fbm((x - e) / scale, y / scale, seed, octaves=3)
    ) / (2 * e)
    dy = (
        fbm(x / scale, (y + e) / scale, seed, octaves=3)
        - fbm(x / scale, (y - e) / scale, seed, octaves=3)
    ) / (2 * e)
    vx = dy + math.cos(drift) * drift_strength
    vy = -dx + math.sin(drift) * drift_strength
    return math.atan2(vy, vx)


def voronoi(
    group: Group,
    sites: Sequence[Point],
    width: float,
    height: float,
    *,
    edge_colour: str,
    edge_opacity: float,
    edge_weight: float = 0.6,
    fill_for: Callable[[Polygon], tuple[str, float] | None] | None = None,
    region: Polygon | None = None,
    minimum_area: float = 30.0,
) -> list[Polygon]:
    """Draw the Voronoi network, optionally filling cells through a callback."""
    drawn: list[Polygon] = []
    bounds = region
    for cell in voronoi_cells(list(sites), width, height, pad=-30):
        if bounds is not None:
            cell = clip_to_polygon(cell, bounds)
        if len(cell) < 3 or polygon_area(cell) < minimum_area:
            continue
        drawn.append(cell)
        if fill_for is not None:
            paint = fill_for(cell)
            if paint is not None:
                colour, opacity = paint
                group.poly(cell, colour, opacity)
        group.polyline(cell, edge_colour, edge_weight, edge_opacity, close=True)
    return drawn


# ---------------------------------------------------------------------------
# gratings / interference
# ---------------------------------------------------------------------------


def gratings(
    group: Group,
    region: Polygon,
    families: Sequence[tuple[float, float, str, float, float]],
    *,
    extent: float,
) -> int:
    """Parallel line families clipped to a convex region.

    A family is (pitch, angle, colour, weight, opacity). Where two families have
    slightly different pitch or angle, the difference produces a beat — the
    moire — without any of it being drawn explicitly.
    """
    count = 0
    for pitch, angle, colour, weight, opacity in families:
        direction = (math.cos(angle), math.sin(angle))
        normal = (-direction[1], direction[0])
        k = -extent
        while k < extent:
            hit = segment_in_polygon(scale(normal, k), direction, region)
            if hit:
                group.line(hit[0], hit[1], colour, weight, opacity)
                count += 1
            k += pitch
    return count


# ---------------------------------------------------------------------------
# hexagonal recursion
# ---------------------------------------------------------------------------


def hexaflake(
    group: Group,
    centre: Point,
    radius: float,
    depth: int,
    *,
    fill: str | None,
    opacity: float,
    drop_centre: bool = True,
    outline: str | None = None,
    outline_weight: float = 0.6,
    outline_decay: float = 1.0,
    every_level: bool = False,
    shrink: float = 0.98,
    clip: Polygon | None = None,
) -> int:
    """A hexagon of seven hexagons, recursed.

    Child radius is R / (1 + sqrt(3)) so the seven children exactly fill the
    parent and touch along their edges. With \`drop_centre\` the middle child is
    omitted, leaving the sieve of hexagonal holes.
    """
    drawn = 0
    ratio = 1 / (1 + math.sqrt(3))

    def emit(cx: float, cy: float, r: float, level: int, address: tuple[int, ...]) -> None:
        nonlocal drawn
        if every_level and level > 0 and outline:
            ring = hexagon((cx, cy), r)
            if clip is not None:
                ring = clip_to_polygon(ring, clip)
            if len(ring) >= 3:
                group.polyline(
                    ring,
                    outline,
                    outline_weight * (outline_decay**level),
                    opacity,
                    close=True,
                )
        if level == 0:
            cell = hexagon((cx, cy), r * shrink)
            if clip is not None:
                cell = clip_to_polygon(cell, clip)
                if len(cell) < 3 or polygon_area(cell) < 0.6:
                    return
            if fill is not None:
                group.poly(cell, fill, opacity)
            if outline:
                group.polyline(cell, outline, outline_weight, opacity, close=True)
            drawn += 1
            return
        child = r * ratio
        if not drop_centre:
            emit(cx, cy, child, level - 1, address + (0,))
        for k in range(6):
            angle = k * math.pi / 3
            emit(
                cx + child * math.sqrt(3) * math.cos(angle),
                cy + child * math.sqrt(3) * math.sin(angle),
                child,
                level - 1,
                address + (k + 1,),
            )

    emit(centre[0], centre[1], radius, depth, ())
    return drawn


# ---------------------------------------------------------------------------
# small shared marks used by more than one plate
# ---------------------------------------------------------------------------


def lens(centre: Point, rx: float, ry: float, tilt: float = 0.0, samples: int = 34) -> Polygon:
    points: list[Point] = []
    for k in range(samples):
        angle = math.tau * k / samples
        pinch = 1 - 0.18 * abs(math.cos(angle))
        points.append((centre[0] + rx * math.cos(angle), centre[1] + ry * math.sin(angle) * pinch))
    return [rotate(p, tilt, centre) for p in points]


def band_polygon(width: float, top: float, bottom: float, pad: float = 60.0) -> Polygon:
    return [(-pad, top), (width + pad, top), (width + pad, bottom), (-pad, bottom)]


# ---------------------------------------------------------------------------
# hexagonal facets
# ---------------------------------------------------------------------------


def facet_hexagon(
    group: Group,
    centre: Point,
    radius: float,
    depth: int,
    *,
    tints: Sequence[str],
    outline: str,
    accent: str | None = None,
    accent_at: Point | None = None,
    clip: Polygon | None = None,
    fill_opacity: float = 1.0,
    level_weights: Sequence[float] = (1.2, 0.7, 0.45, 0.3),
    outline_opacity: float = 0.55,
    seed: str = "",
) -> int:
    """A hexagon cut into six triangles, each cut into four, and so on.

    Leaves are filled from a short list of flat tints chosen by radius and by
    the parity of the subdivision, which is what gives a faceted solid rather
    than a gradient. Outlines are drawn at every level with decreasing weight,
    so the recursion is legible as construction linework.
    """
    verts = hexagon(centre, radius, phase=math.pi / 6)
    leaves = 0

    def paint(points: list[Point], level: int) -> None:
        nonlocal leaves
        ring = points
        if clip is not None:
            ring = clip_to_polygon(points, clip)
            if len(ring) < 3:
                return
        if level == depth:
            cx, cy = centroid(points)
            radial = math.hypot(cx - centre[0], cy - centre[1]) / max(radius, 1e-6)
            parity = (round(cx) // 7 + round(cy) // 7) % 2
            value = 0.62 * min(1.0, radial) + 0.3 * parity + 0.18 * (hash01(seed, round(cx), round(cy)) - 0.5)
            index = min(len(tints) - 1, max(0, int(value * len(tints))))
            colour = tints[index]
            if accent and accent_at:
                if math.hypot(cx - accent_at[0], cy - accent_at[1]) < radius * 0.22:
                    colour = accent
            group.poly(ring, colour, fill_opacity)
            leaves += 1
        else:
            weight = level_weights[min(level, len(level_weights) - 1)]
            group.polyline(ring, outline, weight, outline_opacity, close=True)
        if level == 0:
            return

    def subdivide(tri: tuple[Point, Point, Point], level: int) -> None:
        a, b, c = tri
        paint([a, b, c], level)
        if level == 0:
            return
        ab = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        bc = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        ca = ((c[0] + a[0]) / 2, (c[1] + a[1]) / 2)
        subdivide((a, ab, ca), level - 1)
        subdivide((ab, b, bc), level - 1)
        subdivide((ca, bc, c), level - 1)
        subdivide((ab, bc, ca), level - 1)

    for i in range(6):
        subdivide((centre, verts[i], verts[(i + 1) % 6]), depth)
    return leaves

