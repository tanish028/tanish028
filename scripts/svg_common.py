"""Shared helpers for the stats SVGs: consistent typography, colors, and a
prefers-color-scheme-aware shell so the graphics don't go illegible when a
visitor's GitHub is in dark mode. Stdlib only except base64 (stdlib) --
no third-party deps, matching the workflow's "no dependencies to break in
CI" principle.
"""

import base64
import xml.sax.saxutils as xml_escape
from pathlib import Path

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

INK_LIGHT = "#1a1a1a"
INK_DARK = "#f1e7ce"
MUTED_LIGHT = "#5f5a4a"
MUTED_DARK = "#b9ae90"
ACCENT_LIGHT = "#9c4019"
ACCENT_DARK = "#e2794a"
BORDER_LIGHT = "#cdbf9c"
BORDER_DARK = "#3a3226"


def esc(s: str) -> str:
    return xml_escape.escape(str(s))


def font_face(family: str, woff2_path: Path) -> str:
    b64 = base64.b64encode(woff2_path.read_bytes()).decode("ascii")
    return (
        f"@font-face{{font-family:'{family}';"
        f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    )


def shell(width, height, body, extra_css="", alt="stats", font_family="DataMono",
          font_path: Path = None):
    """Wrap SVG body content in a themed, self-contained document."""
    font_path = font_path or (FONT_DIR / "data.woff2")
    face = font_face(font_family, font_path)
    css = f"""
{face}
text{{font-family:'{font_family}',monospace;}}
.ink{{fill:{INK_LIGHT};}}
.muted{{fill:{MUTED_LIGHT};}}
.accent{{fill:{ACCENT_LIGHT};}}
.line{{stroke:{BORDER_LIGHT};}}
@media (prefers-color-scheme: dark) {{
  .ink{{fill:{INK_DARK};}}
  .muted{{fill:{MUTED_DARK};}}
  .accent{{fill:{ACCENT_DARK};}}
  .line{{stroke:{BORDER_DARK};}}
}}
{extra_css}
""".strip()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(alt)}">'
        f"<defs><style>{css}</style></defs>"
        f"{body}"
        f"</svg>"
    )


def write_svg(path: Path, svg_text: str):
    path.write_text(svg_text, encoding="utf-8")
    print(f"[stats] wrote {path} ({len(svg_text)} bytes)")
