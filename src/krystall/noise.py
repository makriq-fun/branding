"""Gradient noise on a lattice, built only from the deterministic hash.

Used to bend otherwise perfect structures: contour strata drift, permafrost
cells are jittered, the moire field wobbles. One octave is usually enough; two
keeps the result from looking like a sine wave.
"""

from __future__ import annotations

import math

from .rng import hash01

_GRADIENTS = [
    (math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8)) for k in range(8)
]


def _smooth(t: float) -> float:
    return t * t * t * (t * (t * 6 - 15) + 10)


def _corner_gradient(ix: int, iy: int, salt: str) -> tuple[float, float]:
    index = int(hash01(salt, ix, iy) * 8) % 8
    return _GRADIENTS[index]


def noise2(x: float, y: float, salt: str = "") -> float:
    """Perlin-style gradient noise in roughly [-1, 1]."""
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    g00 = _corner_gradient(int(x0), int(y0), salt)
    g10 = _corner_gradient(int(x0) + 1, int(y0), salt)
    g01 = _corner_gradient(int(x0), int(y0) + 1, salt)
    g11 = _corner_gradient(int(x0) + 1, int(y0) + 1, salt)
    d00 = g00[0] * fx + g00[1] * fy
    d10 = g10[0] * (fx - 1) + g10[1] * fy
    d01 = g01[0] * fx + g01[1] * (fy - 1)
    d11 = g11[0] * (fx - 1) + g11[1] * (fy - 1)
    sx, sy = _smooth(fx), _smooth(fy)
    top = d00 + (d10 - d00) * sx
    bottom = d01 + (d11 - d01) * sx
    return (top + (bottom - top) * sy) * 2.2


def fbm(x: float, y: float, salt: str = "", octaves: int = 2, gain: float = 0.45) -> float:
    total = 0.0
    amplitude = 1.0
    normal = 0.0
    for octave in range(octaves):
        total += amplitude * noise2(x * (2**octave), y * (2**octave), f"{salt}/{octave}")
        normal += amplitude
        amplitude *= gain
    return total / normal if normal else 0.0
