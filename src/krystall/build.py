"""Build entry point: every asset, then the contact sheets."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from . import config as config_module
from .config import Config
from .fields import render_plate
from .marks import avatar_svg, mark_svg

DIST = config_module.DIST_DIR


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f"  {path.relative_to(config_module.ROOT)}  {len(text) / 1024:.1f} kB")


def build_plates(config: Config) -> None:
    print("plates")
    for profile in config.profiles:
        for theme_name in ("light", "dark"):
            svg = render_plate(profile, config.themes[theme_name], config)
            suffix = "" if theme_name == "light" else "-dark"
            write(DIST / "art" / f"plate-{profile.slug}{suffix}.svg", svg)


def build_specimen(config: Config) -> None:
    print("specimen")
    from .fields import specimen_svg

    for theme_name, suffix in (("light", ""), ("dark", "-dark")):
        write(
            DIST / "art" / f"specimen{suffix}.svg",
            specimen_svg(config, config.themes[theme_name]),
        )


def build_marks(config: Config) -> None:
    print("marks")
    for profile in config.profiles:
        for theme_name, suffix in (("light", ""), ("dark", "-dark")):
            svg = mark_svg(profile, config.themes[theme_name])
            write(DIST / "art" / f"mark-{profile.slug}{suffix}.svg", svg)
        avatar = avatar_svg(profile, config.themes["light"])
        write(DIST / "art" / f"avatar-{profile.slug}.svg", avatar)
        png = DIST / "avatars" / f"{profile.slug}.png"
        png.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "rsvg-convert",
                "--width",
                "512",
                "--height",
                "512",
                "--background-color",
                "none",
                "--output",
                str(png),
                str(DIST / "art" / f"avatar-{profile.slug}.svg"),
            ],
            check=True,
        )
        print(f"  {png.relative_to(config_module.ROOT)}  {png.stat().st_size / 1024:.1f} kB")


def contact_sheets(config: Config) -> None:
    from .preview import (
        render_contact_sheet,
        render_mark_sheet,
        render_plate_sheet,
        render_profile,
    )

    print("previews")
    for theme_name, suffix in (("light", ""), ("dark", "-dark")):
        write(
            DIST / "preview" / f"index{suffix}.html",
            render_contact_sheet(config, theme_name),
        )
        write(
            DIST / "preview" / f"plates{suffix}.html",
            render_plate_sheet(config, theme_name),
        )
        write(
            DIST / "preview" / f"marks{suffix}.html",
            render_mark_sheet(config, theme_name),
        )
        for profile in config.profiles:
            write(
                DIST / "profiles" / profile.slug / f"preview{suffix}.html",
                render_profile(config, profile.slug, theme_name),
            )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="krystall")
    parser.add_argument("command", nargs="?", default="build")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    config = config_module.load()

    if args.command == "serve":
        from .server import serve

        return serve(port=8788)

    if args.command == "sync":
        from .sync import sync

        return sync(config, dry_run=args.dry_run)

    from .readme import build_readmes

    build_plates(config)
    build_marks(config)
    build_specimen(config)
    build_readmes(config, DIST)
    contact_sheets(config)
    return 0


if __name__ == "__main__":
    sys.exit(main())
