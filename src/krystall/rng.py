"""Deterministic pseudo-randomness.

Nothing here depends on the host, the Python version or the clock: a seed plus
a stream index always yields the same number. That is what makes the plates
reproducible and lets artwork be keyed on a profile name.
"""

from __future__ import annotations

import hashlib
import math

_MASK = (1 << 64) - 1
_GOLDEN = 0x9E3779B97F4A7C15


def _mix(x: int) -> int:
    """splitmix64 finaliser."""
    x = (x + _GOLDEN) & _MASK
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


class Rng:
    """A counter-based generator: stable across platforms and Python versions."""

    def __init__(self, seed: str, stream: int = 0) -> None:
        digest = hashlib.sha256(f"{seed}/{stream}".encode()).digest()
        self._state = int.from_bytes(digest[:8], "big")
        self._counter = 0

    def _next(self) -> int:
        self._counter += 1
        return _mix(self._state ^ (self._counter * _GOLDEN))

    def random(self) -> float:
        return (self._next() >> 11) / float(1 << 53)

    def uniform(self, lo: float, hi: float) -> float:
        return lo + (hi - lo) * self.random()

    def integer(self, lo: int, hi: int) -> int:
        """Inclusive on both ends."""
        return lo + int(self.random() * (hi - lo + 1))

    def choice(self, seq):
        return seq[min(len(seq) - 1, int(self.random() * len(seq)))]

    def chance(self, probability: float) -> bool:
        return self.random() < probability

    def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        u1 = max(self.random(), 1e-12)
        u2 = self.random()
        return mu + sigma * math.sqrt(-2.0 * math.log(u1)) * math.cos(2 * math.pi * u2)


def hash01(*parts: object) -> float:
    """Stable hash to [0,1) for lattice noise: no state, no allocation."""
    text = "|".join(str(p) for p in parts)
    digest = hashlib.blake2b(text.encode(), digest_size=8).digest()
    return int.from_bytes(digest, "big") / float(1 << 64)
