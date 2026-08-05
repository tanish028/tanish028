#!/usr/bin/env python3
"""
Generate a self-typing ASCII portrait SVG from a photo.

Pipeline: background cutout -> grayscale -> bilateral filter -> CLAHE ->
darkening curve -> downsample to a character grid -> map to a brightness
ramp -> render as an SVG where each row wipes in via SMIL animation.

Usage:
    python3 scripts/generate_portrait.py photo.jpg hd-portrait.svg

Dependencies (see ../SETUP.md):
    pillow numpy opencv-python-headless rembg onnxruntime

If rembg / onnxruntime aren't available (e.g. a quick local check without
the ~176MB model), this falls back to a simple color-distance chroma-key
against the photo's corner color. That fallback only works well on a
plain, fairly uniform background -- for anything else, install rembg.
"""

import base64
import sys
import xml.sax.saxutils as xml_escape
from pathlib import Path

import cv2
import numpy as np

# ---------------------------------------------------------------------------
# Tunables. The guide's own defaults (CLAHE clip 3.0, curve exponent 1.7)
# assume dramatic 45-degree side lighting. These are softer defaults that
# tested better against fairly evenly-lit photos -- raise them back toward
# the guide's originals if your source photo has strong directional shadow.
# ---------------------------------------------------------------------------
COLS = 90                       # character columns; keep <=90-100 for page width
RAMP = " .`:-=+*cs#%@"          # index 0 = blank/background, last = darkest ink
CLAHE_CLIP = 2.0
CLAHE_TILES = (8, 8)
CURVE_EXPONENT = 1.4
BILATERAL_D = 11
BILATERAL_SIGMA = 50

# crop padding around the detected face box, as a fraction of the box size.
# tuned for a fairly voluminous hairstyle -- reduce PAD_TOP if your photo
# has shorter hair, so the face fills more of the frame (see SETUP.md).
PAD_TOP = 0.28
PAD_BOT = 0.20
PAD_SIDE = 0.08

FONT_SIZE = 12.9
CHAR_W = round(FONT_SIZE * 0.600, 3)   # DejaVu Sans Mono / JetBrains Mono advance
LINE_H = FONT_SIZE * 1.15
ROW_STAGGER = 0.09     # seconds between each row starting its wipe
ROW_DURATION = 0.6     # seconds for a single row to finish wiping in


def detect_face_box(gray_full):
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = cascade.detectMultiScale(
        gray_full, scaleFactor=1.05, minNeighbors=6, minSize=(150, 150)
    )
    if len(faces) == 0:
        raise SystemExit(
            "No face detected. Crop the photo to roughly chin-to-hairline "
            "yourself and pass --no-detect (or edit PAD_* / the crop box "
            "directly in this script)."
        )
    # pick the largest detected face
    return max(faces, key=lambda f: f[2] * f[3])


def remove_background(photo_bgr):
    """Return a boolean mask of background pixels (True = background)."""
    try:
        from rembg import remove
        from PIL import Image

        rgb = cv2.cvtColor(photo_bgr, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        cut = remove(pil_img)  # RGBA, alpha=0 on background
        alpha = np.array(cut)[:, :, 3]
        return alpha < 16
    except Exception as exc:  # pragma: no cover - fallback path
        print(f"[portrait] rembg unavailable ({exc}); falling back to "
              f"color-distance chroma-key. Install rembg for real cutouts.",
              file=sys.stderr)
        h, w = photo_bgr.shape[:2]
        corner = np.concatenate([
            photo_bgr[0:15, 0:15].reshape(-1, 3),
            photo_bgr[0:15, -15:].reshape(-1, 3),
        ]).mean(axis=0)
        dist = np.sqrt(((photo_bgr.astype(np.float64) - corner) ** 2).sum(axis=2))
        return dist < 28


def build_ascii_grid(photo_path: Path):
    src = cv2.imread(str(photo_path))
    if src is None:
        raise SystemExit(f"Could not read {photo_path}")

    gray_full = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
    x, y, w, h = detect_face_box(gray_full)

    pad_top, pad_bot, pad_side = int(h * PAD_TOP), int(h * PAD_BOT), int(w * PAD_SIDE)
    left = max(0, x - pad_side)
    right = min(src.shape[1], x + w + pad_side)
    top = max(0, y - pad_top)
    bottom = min(src.shape[0], y + h + pad_bot)
    crop = src[top:bottom, left:right]

    bg_mask = remove_background(crop)

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float64)
    gray[bg_mask] = 255.0
    gray = gray.astype(np.uint8)

    smoothed = cv2.bilateralFilter(
        gray, d=BILATERAL_D, sigmaColor=BILATERAL_SIGMA, sigmaSpace=BILATERAL_SIGMA
    )
    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_TILES)
    contrasted = clahe.apply(smoothed)
    contrasted[bg_mask] = 255  # CLAHE can re-texture the flattened background

    curved = (np.power(contrasted.astype(np.float64) / 255.0, CURVE_EXPONENT) * 255)
    curved = curved.astype(np.uint8)

    ch, cw = curved.shape
    rows = max(1, int(COLS * (ch / cw) * 0.48))
    resized = cv2.resize(curved, (COLS, rows), interpolation=cv2.INTER_AREA)

    n = len(RAMP)
    lines = []
    for row in resized:
        line = "".join(
            RAMP[min(n - 1, int((255 - int(px)) / 255 * (n - 1)))] for px in row
        )
        lines.append(line)
    return lines


def load_font_base64(font_path: Path) -> str:
    return base64.b64encode(font_path.read_bytes()).decode("ascii")


def render_svg(lines, font_woff2_path: Path, out_path: Path):
    cols = len(lines[0])
    rows = len(lines)
    width = round(cols * CHAR_W + 4, 2)
    height = round(rows * LINE_H + 4, 2)

    font_b64 = load_font_base64(font_woff2_path)

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
                  f'height="{height}" viewBox="0 0 {width} {height}" '
                  f'role="img" aria-label="ASCII self-portrait">')
    parts.append("<defs><style>")
    parts.append(
        "@font-face{font-family:'PortraitMono';"
        f"src:url(data:font/woff2;base64,{font_b64}) format('woff2');}}"
    )
    parts.append(
        "text{font-family:'PortraitMono',monospace;"
        f"font-size:{FONT_SIZE}px;white-space:pre;fill:#1a1a1a;}}"
    )
    parts.append("</style></defs>")

    full_width = round(cols * CHAR_W, 2)

    for i, line in enumerate(lines):
        y = round((i + 1) * LINE_H, 2)
        rect_y = round(i * LINE_H, 2)
        begin = round(i * ROW_STAGGER, 3)
        safe_line = xml_escape.escape(line)
        parts.append(f'<clipPath id="row{i}">')
        parts.append(
            f'<rect x="0" y="{rect_y}" width="0" height="{round(LINE_H, 2)}">'
            f'<animate attributeName="width" from="0" to="{full_width}" '
            f'dur="{ROW_DURATION}s" begin="{begin}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.2 0 0.2 1"/>'
            f"</rect>"
        )
        parts.append("</clipPath>")
        parts.append(
            f'<text x="0" y="{y}" clip-path="url(#row{i})" '
            f'xml:space="preserve">{safe_line}</text>'
        )
        # small cursor block riding the wipe edge
        parts.append(
            f'<rect x="0" y="{rect_y}" width="{round(CHAR_W, 2)}" '
            f'height="{round(LINE_H, 2)}" fill="#9c4019">'
            f'<animate attributeName="x" from="0" to="{full_width}" '
            f'dur="{ROW_DURATION}s" begin="{begin}s" fill="freeze" '
            f'calcMode="spline" keySplines="0.2 0 0.2 1"/>'
            f'<set attributeName="opacity" to="0" '
            f'begin="{round(begin + ROW_DURATION, 3)}s" fill="freeze"/>'
            f"</rect>"
        )

    parts.append("</svg>")
    out_path.write_text("\n".join(parts), encoding="utf-8")
    total_time = round((rows - 1) * ROW_STAGGER + ROW_DURATION, 1)
    print(f"[portrait] wrote {out_path} ({cols}x{rows} chars, "
          f"~{total_time}s to finish typing)")


def main():
    if len(sys.argv) < 3:
        print("usage: generate_portrait.py <photo> <output.svg> "
              "[font.woff2]", file=sys.stderr)
        raise SystemExit(1)

    photo_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    font_path = Path(sys.argv[3]) if len(sys.argv) > 3 else (
        Path(__file__).resolve().parent.parent / "fonts" / "ramp.woff2"
    )

    lines = build_ascii_grid(photo_path)
    render_svg(lines, font_path, out_path)


if __name__ == "__main__":
    main()
