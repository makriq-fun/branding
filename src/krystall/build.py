"""Build entry point: generate every asset, every README, and the contact sheet."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from . import config as config_module
from .config import Config, Profile
from .fields import render_plate

DIST = config_module.DIST_DIR


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f"  {path.relative_to(config_module.ROOT)}  {len(text) / 1024:.1f} kB")


def build_plates(config: Config) -> None:
    print("plates")
    for profile in config.profiles:
        for theme_name in ("light", "dark"):
            theme = config.themes[theme_name]
            svg = render_plate(profile, theme, config)
            suffix = "" if theme_name == "light" else "-dark"
            write(DIST / "art" / f"plate-{profile.slug}{suffix}.svg", svg)


def contact_sheet(config: Config) -> None:
    from .preview import render_contact_sheet, render_plate_sheet

    for theme_name in ("light", "dark"):
        suffix = "" if theme_name == "light" else "-dark"
        write(
            DIST / "preview" / f"index{suffix}.html",
            render_contact_sheet(config, theme_name),
        )
        write(
            DIST / "preview" / f"plates{suffix}.html",
            render_plate_sheet(config, theme_name),
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="krystall")
    parser.add_argument("command", nargs="?", default="build")
    parser.add_argument("--only", default="all")
    args = parser.parse_args(argv)

    config = config_module.load()

    if args.command == "serve":
        from .server import serve

        return serve(port=8788)

    build_plates(config)
    contact_sheet(config)
    return 0


if __name__ == "__main__":
    sys.exit(main())
