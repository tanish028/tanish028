#!/usr/bin/env python3
"""
Draw four SVGs from your own GitHub contribution data via the GraphQL API:
stats.svg (hero total + weekly sparkline), streak.svg, langs.svg, year.svg.

Stdlib only -- urllib for the API, nothing to break in CI.

Requires:
    GITHUB_TOKEN  -- the workflow's built-in token is enough, no PAT needed
    GH_LOGIN      -- github.repository_owner in the workflow

Two determinism traps this avoids (see the write-up this repo is based on):
  1. The contribution window is pinned to whole UTC days, not "now minus
     365 days", so two runs on the same date always bucket weeks the same.
  2. Repositories are filtered to `privacy: PUBLIC` so the workflow's
     token (which can't see your private repos) and your own token agree.
"""

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_common import esc, shell, write_svg, FONT_DIR, font_face  # noqa: E402

API_URL = "https://api.github.com/graphql"
RAMP = " .`:-=+*cs#%@"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC,
                  isFork: false) {
      nodes {
        name
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
  }
}
"""


def graphql(query, variables, token):
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]


def fetch(login, token):
    now = dt.datetime.now(dt.timezone.utc)
    to = now.replace(hour=23, minute=59, second=59, microsecond=0)
    frm = (now - dt.timedelta(days=364)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    data = graphql(
        QUERY,
        {"login": login, "from": frm.isoformat(), "to": to.isoformat()},
        token,
    )
    return data["user"]


# ---------------------------------------------------------------------------
# stats.svg -- hero total + weekly sparkline (bars, not a line: daily counts
# are sparse/discrete, so a line would imply continuity that isn't there)
# ---------------------------------------------------------------------------
def build_stats_svg(user, out_path: Path):
    cal = user["contributionsCollection"]["contributionCalendar"]
    total = cal["totalContributions"]
    weeks = cal["weeks"]

    weekly_totals = [
        sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks
    ]
    recent = weekly_totals[-20:] if len(weekly_totals) > 20 else weekly_totals
    peak = max(recent) if recent and max(recent) > 0 else 1

    width, height = 480, 160
    chart_x, chart_y, chart_w, chart_h = 20, 70, width - 40, 60
    bar_w = chart_w / max(1, len(recent))

    bars = []
    for i, val in enumerate(recent):
        bar_h = round((val / peak) * chart_h, 1)
        x = round(chart_x + i * bar_w, 1)
        y = round(chart_y + chart_h - bar_h, 1)
        cls = "accent" if val > 0 else "line"
        bars.append(
            f'<rect x="{x}" y="{y}" width="{round(bar_w * 0.7, 1)}" '
            f'height="{max(bar_h, 1)}" class="{cls}" fill-opacity="0.85"/>'
        )

    body = (
        f'<text x="20" y="34" font-size="28" font-weight="700" class="ink">'
        f'{total:,}</text>'
        f'<text x="20" y="52" font-size="12" class="muted">'
        f"contributions in the last year</text>"
        f'<line x1="{chart_x}" y1="{chart_y + chart_h}" '
        f'x2="{chart_x + chart_w}" y2="{chart_y + chart_h}" class="line"/>'
        + "".join(bars)
    )
    write_svg(out_path, shell(width, height, body, alt=f"{total} contributions in the last year"))


# ---------------------------------------------------------------------------
# streak.svg -- current + longest streak, with date ranges
# ---------------------------------------------------------------------------
def build_streak_svg(user, out_path: Path):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]

    longest_len, longest_start, longest_end = 0, None, None
    cur_len, cur_start = 0, None
    for d in days:
        if d["contributionCount"] > 0:
            if cur_len == 0:
                cur_start = d["date"]
            cur_len += 1
            if cur_len > longest_len:
                longest_len, longest_start, longest_end = cur_len, cur_start, d["date"]
        else:
            cur_len = 0

    # current streak = the run ending on the most recent day with data
    current_len, current_start = 0, None
    for d in reversed(days):
        if d["contributionCount"] > 0:
            if current_len == 0:
                current_start = d["date"]
            current_len += 1
        else:
            break

    width, height = 480, 140
    divider_x2 = width - 20
    body = (
        f'<text x="20" y="34" font-size="24" font-weight="700" class="ink">'
        f"{current_len} day{'s' if current_len != 1 else ''}</text>"
        f'<text x="20" y="52" font-size="12" class="muted">current streak'
        + (f" · since {esc(current_start)}" if current_start else "")
        + "</text>"
        + f'<line x1="20" y1="70" x2="{divider_x2}" y2="70" class="line"/>'
        + f'<text x="20" y="100" font-size="24" font-weight="700" class="ink">'
        f"{longest_len} day{'s' if longest_len != 1 else ''}</text>"
        f'<text x="20" y="118" font-size="12" class="muted">longest streak'
        + (f" · {esc(longest_start)} → {esc(longest_end)}" if longest_start else "")
        + "</text>"
    )
    write_svg(out_path, shell(width, height, body, alt=f"current streak {current_len} days, longest {longest_len} days"))


# ---------------------------------------------------------------------------
# langs.svg -- top languages by bytes across public, owned, non-fork repos
# ---------------------------------------------------------------------------
def build_langs_svg(user, out_path: Path):
    totals, repo_counts = {}, {}
    for repo in user["repositories"]["nodes"]:
        seen_in_repo = set()
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
            seen_in_repo.add(name)
        for name in seen_in_repo:
            repo_counts[name] = repo_counts.get(name, 0) + 1

    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:6]
    grand_total = sum(v for _, v in ranked) or 1

    width = 500
    row_h = 26
    height = 30 + row_h * len(ranked) + 10

    rows = []
    for i, (name, size) in enumerate(ranked):
        pct = size / grand_total
        y = 30 + i * row_h
        bar_w = round(pct * 230, 1)
        rows.append(
            f'<text x="20" y="{y}" font-size="13" class="ink">{esc(name)}</text>'
            f'<rect x="150" y="{y - 11}" width="230" height="10" class="line" '
            f'fill="none" stroke-width="1"/>'
            f'<rect x="150" y="{y - 11}" width="{bar_w}" height="10" class="accent"/>'
            f'<text x="475" y="{y}" font-size="12" class="muted" text-anchor="end">'
            f"{pct * 100:.0f}%</text>"
        )

    body = "".join(rows)
    write_svg(
        out_path,
        shell(width, height, body, alt="top languages by bytes across public repositories"),
    )


# ---------------------------------------------------------------------------
# year.svg -- one character per day, using the portrait's own ramp
# ---------------------------------------------------------------------------
def build_year_svg(user, out_path: Path):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    all_counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    peak = max(all_counts) if all_counts and max(all_counts) > 0 else 1

    cell = 12
    cols = len(weeks)
    width = 20 + cols * cell + 20
    height = 20 + 7 * cell + 20

    font_path = FONT_DIR / "ramp.woff2"
    n = len(RAMP)
    glyphs = []
    for col, week in enumerate(weeks):
        for row, day in enumerate(week["contributionDays"]):
            count = day["contributionCount"]
            idx = 0 if count == 0 else min(n - 1, 1 + int((count / peak) * (n - 2)))
            ch = RAMP[idx]
            if ch.strip() == "":
                continue
            x = 20 + col * cell
            y = 20 + row * cell + cell * 0.75
            glyphs.append(
                f'<text x="{x}" y="{round(y, 1)}" font-size="{cell}" '
                f'class="accent">{esc(ch)}</text>'
            )

    body = "".join(glyphs)
    extra_css = "text{font-family:'YearRamp',monospace;}"
    face = font_face("YearRamp", font_path)
    svg = shell(width, height, body, extra_css=face + extra_css,
                alt="contribution activity, one character per day, for the last year",
                font_family="YearRamp", font_path=font_path)
    write_svg(out_path, svg)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("GH_LOGIN")
    if not token or not login:
        raise SystemExit("Set GITHUB_TOKEN and GH_LOGIN environment variables.")

    user = fetch(login, token)

    out_dir = Path(__file__).resolve().parent.parent
    build_stats_svg(user, out_dir / "stats.svg")
    build_streak_svg(user, out_dir / "streak.svg")
    build_langs_svg(user, out_dir / "langs.svg")
    build_year_svg(user, out_dir / "year.svg")


if __name__ == "__main__":
    main()
