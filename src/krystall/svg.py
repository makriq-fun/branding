"""A very small SVG writer.

Fragments are collected as strings, points are formatted with one decimal, and
the document is assembled with a fixed structure so the output is diffable.
"""

from __future__ import annotations

from .geom import Point, Polygon


def num(value: float) -> str:
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def points(seq: list[Point] | Polygon) -> str:
    return " ".join(f"{num(x)},{num(y)}" for x, y in seq)


def path_from_points(seq: list[Point], close: bool = False) -> str:
    if not seq:
        return ""
    head = f"M{num(seq[0][0])} {num(seq[0][1])}"
    body = " ".join(f"L{num(x)} {num(y)}" for x, y in seq[1:])
    tail = "Z" if close else ""
    return f"{head} {body} {tail}".strip()


class Doc:
    def __init__(self, width: float, height: float, background: str | None = None) -> None:
        self.width = width
        self.height = height
        self.background = background
        self.groups: list[tuple[str, list[str]]] = []

    def group(self, name: str, comments: list[str] | None = None) -> "Group":
        return Group(self, name, comments)

    def render(self) -> str:
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {num(self.width)} {num(self.height)}" '
            f'width="{num(self.width)}" height="{num(self.height)}" '
            f'role="img" preserveAspectRatio="xMidYMid slice">'
        )
        body: list[str] = []
        if self.background:
            body.append(
                f'<rect width="{num(self.width)}" height="{num(self.height)}" '
                f'fill="{self.background}"/>'
            )
        for name, fragments in self.groups:
            if not fragments:
                continue
            body.append(f'<g id="{name}">')
            body.extend(fragments)
            body.append("</g>")
        return "\n".join([head, *body, "</svg>", ""])


class Group:
    def __init__(self, doc: Doc, name: str, comments: list[str] | None = None) -> None:
        self.fragments: list[str] = []
        self.name = name
        if comments:
            self.fragments.extend(f"<!-- {c} -->" for c in comments)
        doc.groups.append((name, self.fragments))

    def poly(self, seq: list[Point] | Polygon, fill: str, opacity: float | None = None) -> None:
        if len(seq) < 3:
            return
        extra = f' fill-opacity="{num(opacity)}"' if opacity is not None else ""
        self.fragments.append(f'<polygon points="{points(seq)}" fill="{fill}"{extra}/>')

    def polyline(
        self,
        seq: list[Point],
        stroke: str,
        width: float,
        opacity: float | None = None,
        close: bool = False,
    ) -> None:
        if len(seq) < 2:
            return
        extra = f' stroke-opacity="{num(opacity)}"' if opacity is not None else ""
        self.fragments.append(
            f'<path d="{path_from_points(seq, close)}" fill="none" stroke="{stroke}" '
            f'stroke-width="{num(width)}" stroke-linecap="round" '
            f'stroke-linejoin="round"{extra}/>'
        )

    def line(self, a: Point, b: Point, stroke: str, width: float, opacity: float | None = None) -> None:
        self.polyline([a, b], stroke, width, opacity)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str | None = None,
        stroke: str | None = None,
        width: float = 1.0,
        opacity: float | None = None,
    ) -> None:
        attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'width="{num(w)}"', f'height="{num(h)}"']
        if fill:
            attrs.append(f'fill="{fill}"')
        else:
            attrs.append('fill="none"')
        if stroke:
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{num(width)}"')
        if opacity is not None:
            attrs.append(f'{"fill" if fill else "stroke"}-opacity="{num(opacity)}"')
        self.fragments.append(f"<rect {' '.join(attrs)}/>")

    def comment(self, text: str) -> None:
        self.fragments.append(f"<!-- {text} -->")

    def raw(self, fragment: str) -> None:
        self.fragments.append(fragment)
