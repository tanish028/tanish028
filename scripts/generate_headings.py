#!/usr/bin/env python3
"""
One-off: render the README's section headings as SVGs, since GitHub strips
inline <style>/<font> from markdown, so an image is the only way to put a
custom typeface on a heading. Lowercase mono label + a hairline rule
running to the right edge. Not part of the nightly workflow -- these only
need regenerating if you change the heading text.

Usage: python3 scripts/generate_headings.py
"""

from pathlib import Path

from svg_common import esc, font_face, write_svg, FONT_DIR

HEADINGS = ["activity", "streak", "languages", "year"]
WIDTH = 700
HEIGHT = 34
FONT_SIZE = 15


def build(label: str, out_path: Path):
    face = font_face("HeadingMono", FONT_DIR / "headings.woff2")
    css = f"{face}\ntext{{font-family:'HeadingMono',monospace;}}"
    text_w = len(label) * FONT_SIZE * 0.62
    rule_x1 = text_w + 16
    body = (
        f'<text x="0" y="22" font-size="{FONT_SIZE}" fill="#9c4019">{esc(label)}</text>'
        f'<line x1="{round(rule_x1, 1)}" y1="17" x2="{WIDTH}" y2="17" '
        f'stroke="#cdbf9c" stroke-width="1"/>'
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{esc(label)}">'
        f"<defs><style>{css}</style></defs>{body}</svg>"
    )
    write_svg(out_path, svg)


def main():
    out_dir = Path(__file__).resolve().parent.parent / "assets"
    out_dir.mkdir(exist_ok=True)
    for label in HEADINGS:
        build(label, out_dir / f"heading-{label}.svg")


if __name__ == "__main__":
    main()
