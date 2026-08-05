# Setup

This has to live in a repo named exactly your GitHub username. I can't
create or push to GitHub myself (no GitHub connector is available in this
session), so here's exactly what to run.

## 1. Create the repo and pull these files in

```bash
gh repo create tanish028 --public --clone
cd tanish028
# copy everything from this folder into the new repo folder, then:
git add -A
git commit -m "init: self-generating profile"
```

If you don't have `gh`, create the repo `tanish028/tanish028` in the
GitHub UI instead, then `git clone` it and copy these files in.

## 2. Install the portrait pipeline's dependencies

```bash
pip install pillow numpy opencv-python-headless rembg onnxruntime
```

The first run downloads a ~176MB background-removal model, once, then
cached. I could not run this download myself — this sandbox's network
blocks `release-assets.githubusercontent.com` — so `generate_portrait.py`
currently shipped `hd-portrait.svg` using a fallback (color-distance
background removal, not real `rembg`). It's a reasonable stand-in for a
plain, uniform background like yours, but for a cleaner cutout, regenerate
it once you have `rembg` installed locally:

```bash
python3 scripts/generate_portrait.py photo.jpg hd-portrait.svg
```

Put your source photo at `photo.jpg` in the repo root first (it's
git-ignored, won't get committed). Re-run any time you want to swap the
photo or retune `CLAHE_CLIP` / `CURVE_EXPONENT` / `PAD_TOP` at the top of
the script — see the comments there for what each one does.

## 3. Push, then check the workflow runs

```bash
git push
```

Go to the repo's Actions tab and run "refresh stats" manually once
(`workflow_dispatch`) to generate `stats.svg`, `streak.svg`, `langs.svg`,
`year.svg` for the first time — after that it runs nightly on its own via
the cron schedule already in `.github/workflows/refresh-stats.yml`. No
token setup needed; the built-in `GITHUB_TOKEN` is enough.

## 4. Force GitHub to notice the README

A newly created profile README is sometimes cached. If it doesn't show up
on your profile page after pushing, open the README through the GitHub
web UI and save it once (even with no changes) to force a refresh.

## 5. Set your bio and pinned repos manually

Both are UI-only — there's no API for either with a CLI-scoped token.

---

## What I tested vs. what I couldn't

- **Portrait pipeline**: ran end-to-end on your photo. The background
  cutout and grayscale processing are solid (checked in isolation); the
  final ASCII render is moodier than crisp, for the reasons discussed
  earlier (fairly even lighting, dark hair + dark glasses frames). You
  already said to proceed with it.
- **Stats scripts**: I can't call GitHub's GraphQL API without your
  token, so I built realistic mock contribution/repo data and ran all
  four SVG builders against it — output is well-formed XML and renders
  correctly (checked visually). The GraphQL query itself is written
  against GitHub's documented schema but hasn't hit the real API yet.
  First real run, sanity-check the numbers against your actual profile.
- **Markdown against GitHub's sanitizer**: I could not reach GitHub's
  `POST /markdown` API from this sandbox to verify `README.md` renders
  exactly as intended (also network-blocked here). The guide's own advice
  applies — test it there, or just push and look, before relying on it.

## Font substitution

Every SVG embeds a subsetted **DejaVu Sans Mono** instead of the guide's
JetBrains Mono — same reason, couldn't reach Google Fonts' CDN from this
sandbox to download it. DejaVu Sans Mono has the same 0.600em character
advance width, so none of the grid math changes. If you want the exact
JetBrains Mono look:

```bash
pip install fonttools brotli
# download JetBrainsMono-Regular.ttf from https://www.jetbrains.com/lp/mono/
pyftsubset JetBrainsMono-Regular.ttf --text=' .`:-=+*cs#%@' \
  --flavor=woff2 --layout-features='' --no-hinting \
  --output-file=fonts/ramp.woff2
# repeat for fonts/headings.woff2 (--text='acegiklnrstuvy ')
# and fonts/data.woff2 (--unicodes='U+0020-007E')
```
Then re-run `generate_portrait.py` and `generate_headings.py` so the new
font gets embedded.

## Gotchas carried over from the guide

- Verifying with headless Chrome: use a tall viewport, not
  `fullPage: true` — full-page screenshots restart the SMIL animation and
  you'll capture a blank frame.
- Don't regenerate the stats SVGs locally and commit them yourself —
  let the workflow own those files, or you'll get merge conflicts (your
  clock and the workflow's runner bucket a day near a week boundary
  differently).
