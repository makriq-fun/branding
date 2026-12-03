"""A very small Markdown renderer, for the local profile previews only.

It covers exactly the subset the profile READMEs use: headings, paragraphs,
tables, lists, quotes, raw HTML blocks, and inline code, bold and links. GitHub
remains the reference; this exists so typography can be judged locally.
"""

from __future__ import annotations

import html
import re

TICK = chr(96)

INLINE_CODE = re.compile(TICK + r"([^" + TICK + r"]+)" + TICK)
BOLD = re.compile(r"\*\*([^*]+)\*\*")
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def inline(text: str) -> str:
    placeholders: dict[str, str] = {}

    def stash(value: str) -> str:
        key = chr(0) + str(len(placeholders)) + chr(0)
        placeholders[key] = value
        return key

    text = INLINE_CODE.sub(lambda m: stash("<code>" + html.escape(m.group(1)) + "</code>"), text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = LINK.sub(lambda m: '<a href="' + m.group(2) + '">' + m.group(1) + "</a>", text)
    for key, value in placeholders.items():
        text = text.replace(key, value)
    return text


def _table(rows: list[str]) -> str:
    cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
    header, body = cells[0], cells[2:]
    out = ["<table><thead><tr>"]
    out += ["<th>" + inline(c) + "</th>" for c in header]
    out += ["</tr></thead><tbody>"]
    for row in body:
        out.append("<tr>" + "".join("<td>" + inline(c) + "</td>" for c in row) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def render(source: str) -> str:
    lines = source.splitlines()
    out: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.lstrip().startswith("<"):
            block: list[str] = []
            while index < len(lines):
                current = lines[index]
                stripped = current.strip()
                if stripped.startswith("<"):
                    block.append(current)
                    index += 1
                elif not stripped:
                    index += 1
                    if block and "</picture>" not in block[-1]:
                        break
                else:
                    break
            out.append("\n".join(block))
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            out.append("<h" + str(level) + ">" + inline(line[level:].strip()) + "</h" + str(level) + ">")
            index += 1
            continue
        if line.startswith("|"):
            rows: list[str] = []
            while index < len(lines) and lines[index].startswith("|"):
                rows.append(lines[index])
                index += 1
            out.append(_table(rows))
            continue
        if line.startswith("- "):
            items: list[str] = []
            while index < len(lines) and lines[index].startswith("- "):
                items.append(lines[index][2:].strip())
                index += 1
            out.append("<ul>" + "".join("<li>" + inline(i) + "</li>" for i in items) + "</ul>")
            continue
        if line.startswith("> "):
            quoted: list[str] = []
            while index < len(lines) and lines[index].startswith("> "):
                quoted.append(lines[index][2:].strip())
                index += 1
            out.append("<blockquote>" + inline(" ".join(quoted)) + "</blockquote>")
            continue
        paragraph: list[str] = []
        while (
            index < len(lines)
            and lines[index].strip()
            and not lines[index].lstrip().startswith(("#", "|", "- ", ">", "<"))
        ):
            paragraph.append(lines[index].strip())
            index += 1
        out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    return "\n".join(out)
