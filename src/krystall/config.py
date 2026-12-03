"""Configuration loading: palette + profile parameters."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"
DIST_DIR = ROOT / "dist"
TEMPLATE_DIR = ROOT / "templates"


@dataclass(frozen=True)
class Ramp:
    night: str
    abyss: str
    fjord: str
    steel: str
    glacier: str
    frost: str
    mist: str
    snow: str
    paper: str

    def __getitem__(self, name: str) -> str:
        return getattr(self, name)


@dataclass(frozen=True)
class Theme:
    """Semantic colour names resolved against the ramp."""

    name: str
    ramp: "Ramp"
    field: str
    ink: str
    line: str
    mid: str
    soft: str
    pale: str
    mass: str
    mass_ink: str


@dataclass(frozen=True)
class Profile:
    slug: str
    order: int
    title: str
    role: str
    repo: str
    accent: str
    plate: str
    mark: str
    seed: str
    subtitle: str


@dataclass
class Config:
    ramp: Ramp
    themes: dict[str, Theme]
    profiles: list[Profile]
    meta: dict = field(default_factory=dict)


def _theme(ramp: Ramp, name: str, table: dict) -> Theme:
    return Theme(
        name=name,
        ramp=ramp,
        field=ramp[table["field"]],
        ink=ramp[table["ink"]],
        line=ramp[table["line"]],
        mid=ramp[table["mid"]],
        soft=ramp[table["soft"]],
        pale=ramp[table["pale"]],
        mass=ramp[table["mass"]],
        mass_ink=ramp[table["mass_ink"]],
    )


def load() -> Config:
    palette_doc = tomllib.loads((CONFIG_DIR / "palette.toml").read_text())
    profile_doc = tomllib.loads((CONFIG_DIR / "profiles.toml").read_text())

    ramp = Ramp(**palette_doc["ramp"])
    themes = {
        "light": _theme(ramp, "light", palette_doc["light"]),
        "dark": _theme(ramp, "dark", palette_doc["dark"]),
    }
    profiles = [
        Profile(slug=slug, **table) for slug, table in profile_doc["profiles"].items()
    ]
    profiles.sort(key=lambda p: p.order)
    return Config(ramp=ramp, themes=themes, profiles=profiles, meta=profile_doc["meta"])
