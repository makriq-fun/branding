"""Screenshot pages with headless Chromium through Playwright.

Used for two things only: reviewing the contact sheet while designing, and
capturing the finished profiles for documentation. The browser comes from the
Nix dev shell, so nothing is downloaded at runtime.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def shoot(
    page_path: str,
    out: Path,
    width: int = 1400,
    scheme: str = "light",
    full_page: bool = True,
    scale: float = 2.0,
) -> None:
    url = page_path if "://" in page_path else Path(page_path).resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
        page = browser.new_page(
            viewport={"width": width, "height": 1000},
            device_scale_factor=scale,
            color_scheme="dark" if scheme == "dark" else "light",
        )
        page.goto(url, wait_until="load")
        page.wait_for_timeout(400)
        out.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out), full_page=full_page)
        browser.close()
        print(f"{out}  {width}px  {scheme}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--page", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--width", type=int, default=1400)
    parser.add_argument("--scheme", default="light", choices=["light", "dark"])
    parser.add_argument("--viewport", action="store_true", help="crop to the viewport")
    parser.add_argument("--scale", type=float, default=2.0)
    args = parser.parse_args()
    shoot(args.page, Path(args.out), args.width, args.scheme, not args.viewport, args.scale)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
