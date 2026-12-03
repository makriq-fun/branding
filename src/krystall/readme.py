"""Profile READMEs: template plus banner, written into dist.

The words live in templates/, one file per profile, so they can be edited
without touching the generator. The banner is the only generated part.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from .config import Config, Profile, ROOT, TEMPLATE_DIR

ALT = {
    "makriq": "Plate 01: layered contour lines under a single horizon, deep blue on snow.",
    "makriq-org": "Plate 02: a field of polygonal cells, interrupted by a dark vertical band.",
    "makriq-fun": "Plate 03: wind streamlines crossing a slanted dark mass.",
    "makriq-nix": "Plate 04: a hexagonal crystal cut into facets, reversing as it crosses a dark band.",
}

BANNER = """<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/plate-dark.svg?v={revision}">
  <img src="assets/plate.svg?v={revision}" alt="{alt}" width="100%">
</picture>

"""


def build_readme(profile: Profile, revision: int = 1) -> str:
    template = (TEMPLATE_DIR / f"{profile.slug}.md").read_text()
    banner = BANNER.format(alt=ALT.get(profile.slug, ""), revision=revision)
    return banner + template.rstrip() + "\n"


def write_profile(profile: Profile, dist: Path, revision: int = 1) -> None:
    target = dist / "profiles" / profile.slug
    assets = target / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (target / "README.md").write_text(build_readme(profile, revision))
    shutil.copyfile(dist / "art" / f"plate-{profile.slug}.svg", assets / "plate.svg")
    shutil.copyfile(dist / "art" / f"plate-{profile.slug}-dark.svg", assets / "plate-dark.svg")


def build_readmes(config: Config, dist: Path) -> None:
    print("readmes")
    revision = int(config.meta.get("revision", 1))
    for profile in config.profiles:
        write_profile(profile, dist, revision)
        path = dist / "profiles" / profile.slug / "README.md"
        print(f"  {path.relative_to(ROOT)}  {path.stat().st_size / 1024:.1f} kB")
