"""Local preview: contact sheet and native-size plate sheet.

The previews are the review surface. Plates are judged at the size they are
drawn at, then at phone width, then as avatars at 32 and 64 px.
"""

from __future__ import annotations

from .config import Config

SHELL = """<!doctype html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<title>krystall - {title}</title>
<style>
  :root {{
    --ground: {ground};
    --text: {text};
    --muted: {muted};
    --rule: {rule};
    --field: {field};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--ground);
    color: var(--text);
    font: 400 14px/1.5 "Helvetica Neue", Helvetica, Arial, sans-serif;
    padding: 40px 32px 72px;
  }}
  h1 {{ font-size: 12px; letter-spacing: 0.18em; text-transform: uppercase; font-weight: 500; margin: 0 0 6px; }}
  p.lede {{ margin: 0 0 24px; color: var(--muted); max-width: 62ch; }}
  h2 {{ font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); font-weight: 500;
       margin: 44px 0 14px; border-top: 1px solid var(--rule); padding-top: 10px; }}
  figure {{ margin: 0 0 26px; }}
  .plate {{ display: block; width: 100%; max-width: 1200px; }}
  .native {{ width: 1200px; max-width: none; }}
  .phone {{ width: 380px; }}
  .row {{ display: flex; gap: 24px; align-items: flex-end; flex-wrap: wrap; }}
  .caption {{ font-size: 11px; letter-spacing: 0.1em; color: var(--muted); text-transform: uppercase; margin-top: 8px; }}
  .marks {{ display: flex; gap: 18px; align-items: center; }}
  .marks img.s {{ width: 32px; height: 32px; }}
  .marks img.m {{ width: 48px; height: 48px; }}
  .marks img.l {{ width: 120px; height: 120px; }}
</style>
</head>
<body>
<h1>krystall</h1>
<p class="lede">{lede}</p>
{body}
</body>
</html>
"""


def _page(config: Config, theme_name: str, title: str, lede: str, body: str) -> str:
    theme = config.themes[theme_name]
    return SHELL.format(
        theme=theme_name,
        title=title,
        lede=lede,
        body=body,
        ground=theme.field,
        text=theme.ink,
        muted=theme.mid,
        rule=theme.pale,
        field=theme.field,
    )


def render_contact_sheet(config: Config, theme_name: str = "light") -> str:
    sections: list[str] = []
    for profile in config.profiles:
        sections.append(
            f'<figure><img class="plate" src="../art/plate-{profile.slug}.svg" alt="">'
            f'<div class="caption">{profile.title} - plate {profile.order:02d}</div></figure>'
        )
    sections.append('<h2>phone width</h2><div class="row">')
    for profile in config.profiles:
        sections.append(
            f'<figure><img class="plate phone" src="../art/plate-{profile.slug}.svg" alt=""></figure>'
        )
    sections.append("</div>")
    return _page(
        config,
        theme_name,
        "contact sheet",
        "Plates 01-04 at column width, then at phone width.",
        "\n".join(sections),
    )


def render_plate_sheet(config: Config, theme_name: str = "light") -> str:
    sections = []
    for profile in config.profiles:
        sections.append(
            f'<figure><img class="native" src="../art/plate-{profile.slug}.svg" alt="">'
            f'<div class="caption">{profile.title} - plate {profile.order:02d} - {profile.plate}</div></figure>'
        )
    return _page(
        config,
        theme_name,
        "plates, native size",
        "Each plate at 1200 x 320, the size it is drawn at.",
        "\n".join(sections),
    )
