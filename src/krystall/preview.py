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
  .marks {{ display: flex; gap: 24px; align-items: flex-end; }}
  .avatars {{ display: flex; gap: 14px; align-items: flex-end; }}
  .avatars img.s {{ width: 32px; height: 32px; border-radius: 50%; }}
  .avatars img.s:first-child {{ width: 24px; height: 24px; }}
  .avatars img.m {{ width: 48px; height: 48px; border-radius: 50%; }}
  .avatars img.l {{ width: 112px; height: 112px; border-radius: 50%; }}
  .glyphs {{ display: flex; gap: 14px; align-items: center; }}
  .glyphs img {{ width: 48px; height: 48px; }}
  .glyphs img.on-dark {{ background: #0A1622; border-radius: 6px; }}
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


def render_mark_sheet(config: Config, theme_name: str = "light") -> str:
    rows = []
    for profile in config.profiles:
        marks = "".join(
            f'<img class="{cls}" src="../avatars/{profile.slug}.png" alt="">'
            for cls in ("s", "s", "m", "l")
        )
        glyph_light = f'<img class="glyph" src="../art/mark-{profile.slug}.svg" alt="">'
        glyph_dark = f'<img class="glyph on-dark" src="../art/mark-{profile.slug}-dark.svg" alt="">'
        rows.append(
            f'<figure class="marks"><div class="avatars">{marks}</div>'
            f'<div class="glyphs">{glyph_light}{glyph_dark}</div>'
            f'<div class="caption">{profile.title} - avatar at 24, 24, 48, 112 px; mark on light and dark</div>'
            f"</figure>"
        )
    return _page(
        config,
        theme_name,
        "marks and avatars",
        "Avatars are the 512 px PNG GitHub receives, shown at the sizes people see them.",
        "\n".join(rows),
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
GITHUB = """<!doctype html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<title>{slug} - profile preview</title>
<style>
  :root {{
    --bg: {bg};
    --fg: {fg};
    --muted: {muted};
    --border: {border};
    --subtle: {subtle};
    --link: {link};
    --code: {code};
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; }}
  body {{
    background: var(--bg);
    color: var(--fg);
    font: 400 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Liberation Sans", "DejaVu Sans", Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    padding: 24px 16px 80px;
  }}
  .shell {{ max-width: 1012px; margin: 0 auto; }}
  .identity {{ display: flex; gap: 20px; align-items: center; margin: 0 0 24px; }}
  .identity img {{ width: 104px; height: 104px; border-radius: 50%; }}
  .identity .name {{ font-size: 26px; font-weight: 600; line-height: 1.2; }}
  .identity .login {{ color: var(--muted); font-size: 20px; font-weight: 300; }}
  .readme {{
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 32px 40px 40px;
  }}
  .readme img {{ max-width: 100%; height: auto; display: block; }}
  .readme h1 {{ font-size: 2em; font-weight: 600; margin: 0 0 16px; padding-bottom: .3em; border-bottom: 1px solid var(--border); }}
  .readme h2 {{ font-size: 1.5em; font-weight: 600; margin: 24px 0 16px; padding-bottom: .3em; border-bottom: 1px solid var(--border); }}
  .readme p {{ margin: 0 0 16px; }}
  .readme a {{ color: var(--link); text-decoration: none; }}
  .readme a:hover {{ text-decoration: underline; }}
  .readme table {{ border-collapse: collapse; margin: 0 0 16px; display: block; overflow: auto; }}
  .readme th, .readme td {{ border: 1px solid var(--border); padding: 6px 13px; text-align: left; }}
  .readme th {{ background: var(--subtle); font-weight: 600; }}
  .readme code {{ background: var(--code); padding: .2em .4em; border-radius: 6px; font-size: 85%;
                  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
  .readme sub {{ font-size: 75%; color: var(--muted); }}
  .readme ul {{ margin: 0 0 16px; padding-left: 2em; }}
  .readme blockquote {{ margin: 0 0 16px; padding: 0 1em; color: var(--muted); border-left: .25em solid var(--border); }}
  @media (max-width: 620px) {{
    body {{ padding: 16px 12px 60px; font-size: 15px; }}
    .identity {{ gap: 14px; }}
    .identity img {{ width: 72px; height: 72px; }}
    .identity .name {{ font-size: 20px; }}
    .identity .login {{ font-size: 15px; }}
    .readme {{ padding: 20px 16px 24px; }}
    .readme h1 {{ font-size: 1.5em; }}
    .readme th, .readme td {{ padding: 5px 8px; font-size: 14px; }}
  }}
</style>
</head>
<body>
<div class="shell">
  <div class="identity">
    <img src="../../avatars/{slug}.png" alt="">
    <div><div class="name">{title}</div><div class="login">{slug}</div></div>
  </div>
  <div class="readme">
{body}
  </div>
</div>
</body>
</html>
"""

LIGHT = dict(
    bg="#ffffff",
    fg="#1f2328",
    muted="#59636e",
    border="#d1d9e0",
    subtle="#f6f8fa",
    link="#0969da",
    code="rgba(129,139,152,0.12)",
)
DARK = dict(
    bg="#0d1117",
    fg="#e6edf3",
    muted="#9198a1",
    border="#3d444d",
    subtle="#151b23",
    link="#4493f8",
    code="rgba(101,108,118,0.2)",
)


def render_profile(config: Config, slug: str, theme_name: str = "light") -> str:
    from . import md
    from .config import ROOT

    profile = next(p for p in config.profiles if p.slug == slug)
    source = (ROOT / "dist" / "profiles" / slug / "README.md").read_text()
    palette = LIGHT if theme_name == "light" else DARK
    return GITHUB.format(
        theme=theme_name,
        slug=slug,
        title=profile.title,
        body=md.render(source),
        **palette,
    )

