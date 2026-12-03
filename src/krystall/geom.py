"""Plane geometry for the plates.

Points are plain (x, y) tuples. Polygons are lists of points in order. Only the
operations the artwork needs are implemented, and each one is exact enough for
drawing at 1200 x 320: half-plane clipping, hexagon construction, point tests.
"""

from __future__ import annotations

import math

Point = tuple[float, float]
Polygon = list[Point]


def add(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def scale(a: Point, k: float) -> Point:
    return (a[0] * k, a[1] * k)


def length(a: Point) -> float:
    return math.hypot(a[0], a[1])


def normalise(a: Point) -> Point:
    n = length(a)
    return (a[0] / n, a[1] / n) if n else (0.0, 0.0)


def rotate(a: Point, angle: float, origin: Point = (0.0, 0.0)) -> Point:
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    x, y = a[0] - origin[0], a[1] - origin[1]
    return (origin[0] + x * cos_a - y * sin_a, origin[1] + x * sin_a + y * cos_a)


def lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def regular_polygon(center: Point, radius: float, sides: int, phase: float = 0.0) -> Polygon:
    return [
        (
            center[0] + radius * math.cos(phase + 2 * math.pi * i / sides),
            center[1] + radius * math.sin(phase + 2 * math.pi * i / sides),
        )
        for i in range(sides)
    ]


def hexagon(center: Point, radius: float, phase: float = 0.0) -> Polygon:
    return regular_polygon(center, radius, 6, phase)


def hex_apothem(radius: float) -> float:
    return radius * math.sqrt(3) / 2


def polygon_area(poly: Polygon) -> float:
    total = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def centroid(poly: Polygon) -> Point:
    area = 0.0
    cx = cy = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        cross = x1 * y2 - x2 * y1
        area += cross
        cx += (x1 + x2) * cross
        cy += (y1 + y2) * cross
    if abs(area) < 1e-12:
        return poly[0] if poly else (0.0, 0.0)
    area *= 0.5
    return (cx / (6 * area), cy / (6 * area))


def clip_halfplane(poly: Polygon, point: Point, inward: Point) -> Polygon:
    """Keep the part of `poly` where dot(p - point, inward) >= 0."""
    if not poly:
        return []
    out: Polygon = []
    count = len(poly)
    for i in range(count):
        current = poly[i]
        nxt = poly[(i + 1) % count]
        d_current = (current[0] - point[0]) * inward[0] + (current[1] - point[1]) * inward[1]
        d_next = (nxt[0] - point[0]) * inward[0] + (nxt[1] - point[1]) * inward[1]
        if d_current >= 0:
            out.append(current)
        if (d_current >= 0) != (d_next >= 0):
            t = d_current / (d_current - d_next)
            out.append(lerp(current, nxt, t))
    return out


def clip_to_rect(poly: Polygon, width: float, height: float, pad: float = 0.0) -> Polygon:
    """Sutherland-Hodgman against the sheet, keeping a small bleed margin."""
    result = list(poly)
    result = clip_halfplane(result, (pad, 0), (1, 0))
    result = clip_halfplane(result, (width - pad, 0), (-1, 0))
    result = clip_halfplane(result, (0, pad), (0, 1))
    result = clip_halfplane(result, (0, height - pad), (0, -1))
    return result


def cross(a: Point, b: Point) -> float:
    return a[0] * b[1] - a[1] * b[0]


def signed_area(poly: Polygon) -> float:
    total = 0.0
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[(i + 1) % len(poly)]
        total += x1 * y2 - x2 * y1
    return total / 2


def clip_to_polygon(poly: Polygon, bounds: Polygon) -> Polygon:
    """Clip a polygon against a convex boundary, in either winding order."""
    if len(poly) < 3 or len(bounds) < 3:
        return []
    ring = list(bounds) if signed_area(bounds) >= 0 else list(reversed(bounds))
    result = list(poly)
    for index in range(len(ring)):
        a = ring[index]
        b = ring[(index + 1) % len(ring)]
        edge = (b[0] - a[0], b[1] - a[1])
        result = clip_halfplane(result, a, (-edge[1], edge[0]))
        if len(result) < 3:
            return []
    return result


def segment_in_polygon(p: Point, direction: Point, poly: Polygon) -> tuple[Point, Point] | None:
    """Clip an infinite line through p along direction to a convex polygon."""
    ts: list[float] = []
    count = len(poly)
    for i in range(count):
        a = poly[i]
        b = poly[(i + 1) % count]
        edge = sub(b, a)
        denom = cross(direction, edge)
        if abs(denom) < 1e-12:
            continue
        offset = sub(a, p)
        t = cross(offset, edge) / denom
        u = cross(offset, direction) / denom
        if -1e-9 <= u <= 1 + 1e-9:
            ts.append(t)
    if len(ts) < 2:
        return None
    t0, t1 = min(ts), max(ts)
    return (add(p, scale(direction, t0)), add(p, scale(direction, t1)))


def voronoi_cells(sites: list[Point], width: float, height: float, pad: float = 0.0) -> list[Polygon]:
    """Voronoi diagram by half-plane clipping: O(n^2), exact, no dependencies."""
    cells: list[Polygon] = []
    for i, site in enumerate(sites):
        cell: Polygon = [
            (pad, pad),
            (width - pad, pad),
            (width - pad, height - pad),
            (pad, height - pad),
        ]
        for j, other in enumerate(sites):
            if i == j:
                continue
            inward = (site[0] - other[0], site[1] - other[1])
            midpoint = ((site[0] + other[0]) / 2, (site[1] + other[1]) / 2)
            cell = clip_halfplane(cell, midpoint, inward)
            if not cell:
                break
        if cell:
            cells.append(cell)
    return cells


def clip_segment_to_rect(
    a: Point, b: Point, x0: float, y0: float, x1: float, y1: float
) -> tuple[Point, Point] | None:
    """Liang-Barsky: the visible part of a segment inside an axis-aligned rect."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in (
        (-dx, a[0] - x0),
        (dx, x1 - a[0]),
        (-dy, a[1] - y0),
        (dy, y1 - a[1]),
    ):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    if t0 > t1:
        return None
    return (
        (a[0] + dx * t0, a[1] + dy * t0),
        (a[0] + dx * t1, a[1] + dy * t1),
    )


def clip_segment_to_polygon(a: Point, b: Point, poly: Polygon) -> tuple[Point, Point] | None:
    """Cyrus-Beck clipping of a segment against a convex polygon."""
    ring = list(poly) if signed_area(poly) >= 0 else list(reversed(poly))
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for index in range(len(ring)):
        p = ring[index]
        q = ring[(index + 1) % len(ring)]
        edge = (q[0] - p[0], q[1] - p[1])
        inward = (-edge[1], edge[0])
        denominator = inward[0] * dx + inward[1] * dy
        numerator = inward[0] * (a[0] - p[0]) + inward[1] * (a[1] - p[1])
        if abs(denominator) < 1e-12:
            if numerator < 0:
                return None
            continue
        t = -numerator / denominator
        if denominator > 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    if t0 > t1:
        return None
    return ((a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1))


def clip_polyline_to_polygon(points: list[Point], poly: Polygon) -> list[list[Point]]:
    """Clip a polyline to a convex polygon, returning the runs that survive."""
    runs: list[list[Point]] = []
    current: list[Point] = []
    for index in range(len(points) - 1):
        visible = clip_segment_to_polygon(points[index], points[index + 1], poly)
        if visible is None:
            if len(current) > 1:
                runs.append(current)
            current = []
            continue
        head, tail = visible
        if (
            not current
            or abs(current[-1][0] - head[0]) > 1e-6
            or abs(current[-1][1] - head[1]) > 1e-6
        ):
            if len(current) > 1:
                runs.append(current)
            current = [head]
        current.append(tail)
    if len(current) > 1:
        runs.append(current)
    return runs


def clip_polyline_to_rect(
    points: list[Point], x0: float, y0: float, x1: float, y1: float
) -> list[list[Point]]:
    """Clip a polyline, returning the runs that remain inside the rectangle."""
    runs: list[list[Point]] = []
    current: list[Point] = []
    for index in range(len(points) - 1):
        visible = clip_segment_to_rect(points[index], points[index + 1], x0, y0, x1, y1)
        if visible is None:
            if len(current) > 1:
                runs.append(current)
            current = []
            continue
        head, tail = visible
        if not current or abs(current[-1][0] - head[0]) > 1e-6 or abs(current[-1][1] - head[1]) > 1e-6:
            if len(current) > 1:
                runs.append(current)
            current = [head]
        current.append(tail)
    if len(current) > 1:
        runs.append(current)
    return runs


def point_in_polygon(point: Point, poly: Polygon) -> bool:
    x, y = point
    inside = False
    count = len(poly)
    for i in range(count):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % count]
        if (y1 > y) != (y2 > y):
            x_hit = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x_hit > x:
                inside = not inside
    return inside
