"""Colour helpers: only what the identity actually needs."""

from __future__ import annotations


def to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def to_hex(rgb: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


def mix(a: str, b: str, t: float) -> str:
    """Linear mix from a (t=0) to b (t=1)."""
    ra, ga, ba = to_rgb(a)
    rb, gb, bb = to_rgb(b)
    return to_hex((ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t))


def tint(base: str, field: str, amount: float) -> str:
    """Move a colour toward the plate's own field colour (for quiet fills)."""
    return mix(base, field, amount)
