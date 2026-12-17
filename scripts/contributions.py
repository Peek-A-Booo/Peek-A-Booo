"""Regenerate the two profile SVGs using the GitHub CLI's active credentials."""

import json
import subprocess
from datetime import date
from pathlib import Path

QUERY = """
query {
  user(login: "Peek-A-Booo") {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionLevel } }
      }
    }
  }
}
"""
LEVELS = [
    "NONE",
    "FIRST_QUARTILE",
    "SECOND_QUARTILE",
    "THIRD_QUARTILE",
    "FOURTH_QUARTILE",
]

ghost = [
    "    ######    ",
    "  ##wwwwww##  ",
    " #wwwwwwwwww# ",
    " #wwwwwwwwww# ",
    "#wwwwwwwwwwww#",
    "#wwww##www##w#",
    "#wwww##www##w#",
    "#wwppwwwwwwpp#",
    "#wwwwwwwwwwww#",
    "#bbbbbbbbbbbb#",
    " ##bb##bb##bb#",
    "   ##  ##  ## ",
]
heart = [" rr rr ", "rrrrrrr", "rrrrrrr", " rrrrr ", "  rrr  ", "   r   "]


def sprite(rows):
    return "".join(
        f'<path fill="{color}" d="'
        + "".join(
            f"M{x * 2} {y * 2}h2v2h-2Z"
            for y, row in enumerate(rows)
            for x, ch in enumerate(row)
            if ch == k
        )
        + '"/>'
        for k, color in zip(
            "#wbpr", ["#15243d", "#fff", "#c4d6f5", "#ffa5b9", "#f43f64"]
        )
        if any(k in row for row in rows)
    )


def render(calendar, mode):
    total = calendar["totalContributions"]
    weeks = calendar["weeks"]
    if not 52 <= len(weeks) <= 54 or not isinstance(total, int):
        raise ValueError("Unexpected calendar")
    months = []
    data = []
    for x, week in enumerate(weeks):
        col = [None] * 7
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            col[d.isoweekday() % 7] = LEVELS.index(day["contributionLevel"])
            if not months or (
                months[-1][1] != d.month and x - months[-1][0] >= 3 and x <= 51
            ):
                months.append((x, d.month))
        data.append(col)
    dark = mode == "dark"
    bg, line, ink, muted, palette = (
        (
            "#0d1523",
            "#2b384d",
            "#f1f5f9",
            "#a5b4ca",
            ["#202c3d", "#10543e", "#138558", "#27bf78", "#68eea3"],
        )
        if dark
        else (
            "#f8fafc",
            "#d1dbea",
            "#10182c",
            "#465874",
            ["#e3eaf1", "#a0eaba", "#4bce89", "#18aa69", "#067546"],
        )
    )
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="140" viewBox="0 0 800 140" role="img" aria-label="{total:,} contributions in the past year">
<style>
text{{font-family:ui-monospace,Menlo,monospace;fill:{muted};font-size:11px}}
.run{{animation:run 12s steps(100) infinite}} .hop{{animation:hop .6s steps(5) infinite}} .love{{animation:love 12s steps(4) infinite}}
@keyframes run{{0%,5%{{transform:translateX(0)}}85%,100%{{transform:translateX(500px)}}0%,96%{{opacity:1}}99%,100%{{opacity:0}}}}
@keyframes hop{{0%,100%{{transform:translateY(0)}}45%,55%{{transform:translateY(-7px)}}}}
@keyframes love{{0%,84%{{transform:translateY(0);opacity:1}}92%,100%{{transform:translateY(-13px);opacity:0}}}}
@keyframes wave{{0%,4%,100%{{transform:translateY(0)}}1.5%{{transform:translateY(-3px);filter:brightness(1.18)}}}}
@media(prefers-reduced-motion:reduce){{g{{animation:none!important}}}}
</style>
<rect x=".5" y=".5" width="799" height="139" rx="16" fill="{bg}" stroke="{line}"/>
<g transform="translate(24 27)"><circle r="3.5" cx="2" fill="#bae6fd"/><circle r="3.5" cx="15" fill="#c4b5fd"/><circle r="3.5" cx="28" fill="#fecdd3"/></g>
<text x="24" y="55" font-weight="bold" letter-spacing="1.4">CONTRIBUTIONS</text>
<text x="22" y="96" style="font:800 40px -apple-system,Arial,sans-serif;fill:{ink};letter-spacing:-1.5px">{total:,}</text>
<text x="24" y="117">in the last year</text>
<path d="M195 24v92" stroke="{line}" stroke-dasharray="3 4"/>
<g transform="translate(228 20)"><g class="run"><g class="hop">{sprite(ghost)}</g></g></g>
<g transform="translate(760 26)"><g class="love">{sprite(heart)}</g></g>'''
    for x, col in enumerate(data):
        s += f'<g transform="translate({228 + x * 10} 48)"><g style="animation:wave 12s steps(4) {0.6 + max(0, x - 1) * 0.192:.3f}s infinite">'
        for y, v in enumerate(col):
            if v is not None:
                s += f'<rect y="{y * 10}" width="8" height="8" rx="1" fill="{palette[v]}"/>'
        s += "</g></g>\n"
    for x, month in months:
        m = [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ][month - 1]
        s += f'<text x="{228 + x * 10}" y="131" style="font-size:10px">{m}</text>'
    return s + "</svg>\n"


if __name__ == "__main__":
    result = json.loads(
        subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + QUERY])
    )
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    print(
        calendar["totalContributions"],
        "contributions through",
        calendar["weeks"][-1]["contributionDays"][-1]["date"],
    )
    for mode in ("light", "dark"):
        (
            Path(__file__).resolve().parents[1] / "assets" / f"contributions-{mode}.svg"
        ).write_text(render(calendar, mode))
