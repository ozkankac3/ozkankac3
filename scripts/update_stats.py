"""Refreshes the live cards from the GitHub API. Standard library only.

GITHUB_TOKEN  required; the default Actions token is enough.
STATS_TOKEN   optional; a read-only token that can see private repositories.
              With it the language card refreshes; without it the stored
              snapshot in data/languages.json is used.
"""
import json
import os
import re
import urllib.request
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from theme import GREEN, THEMES, card, save, svg, text

USER = "ozkankac3"
DATA = Path(__file__).resolve().parent.parent / "data"


def graphql(token, query):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        reply = json.load(r)
    if reply.get("errors"):
        raise SystemExit(f"GitHub API error: {reply['errors']}")
    return reply["data"]


def short(d):
    return f"{d:%b} {d.day}"


def streaks(days):
    """(length, start, end) of the current and longest runs. An empty today does not break a run."""
    runs, start = [], None
    for d, n in days:
        if n and start is None:
            start = d
        elif not n and start is not None:
            runs.append((start, d - timedelta(1)))
            start = None
    if start is not None:
        runs.append((start, days[-1][0]))
    sized = [((b - a).days + 1, a, b) for a, b in runs]
    none = (0, None, None)
    live = sized and sized[-1][2] >= days[-1][0] - timedelta(1)
    return (sized[-1] if live else none), max(sized, key=lambda r: r[0], default=none)


def both(name, draw):
    for mode, t in THEMES.items():
        save(f"live/{name}-{mode}.svg", draw(t))


def heading(t, title, sub=""):
    return text(22, 34, title, 16, t["text"], 700) + (text(388, 34, sub, 12, t["muted"], anchor="end") if sub else "")


def stats_card(days, user):
    total, active = sum(n for _, n in days), sum(1 for _, n in days if n)
    best = max(days, key=lambda d: d[1])
    cells = [(f"{total:,}", "contributions", "blue"), (active, "active days", "purple"),
             (best[1], f"best day, {short(best[0])}", "green"),
             (user["repositories"]["totalCount"], "public repositories", "text")]

    def draw(t):
        body = card(410, 186, t) + heading(t, "GitHub stats", "last 12 months")
        for i, (n, label, c) in enumerate(cells):
            x, y = 22 + i % 2 * 190, 84 + i // 2 * 62
            body += text(x, y, n, 28, t[c], 700) + text(x, y + 20, label, 13, t["muted"])
        return svg(410, 186, body, "GitHub stats: " + ", ".join(f"{n} {l}" for n, l, _ in cells))
    both("stats", draw)


def streak_card(days):
    current, longest = streaks(days)

    def draw(t):
        body = card(410, 186, t) + heading(t, "Contribution streak", "days in a row")
        for x, (n, a, b), label, c in ((112, current, "Current", "green"), (298, longest, "Longest", "purple")):
            share = n / longest[0] if longest[0] else 0
            circ = 2 * 3.14159 * 40
            body += f'<circle cx="{x}" cy="96" r="40" fill="none" stroke="{t["chip"]}" stroke-width="7"/>'
            if share:
                body += (f'<circle cx="{x}" cy="96" r="40" fill="none" stroke="{t[c]}" stroke-width="7" stroke-linecap="round" '
                         f'stroke-dasharray="{share * circ:.1f} {circ + 1:.1f}" transform="rotate(-90 {x} 96)"/>')
            body += text(x, 105, n, 26, t["text"], 700, "middle")
            body += text(x, 160, label, 13, t["text"], 600, "middle")
            body += text(x, 176, f"{short(a)} to {short(b)}" if n else "starts with the next commit", 12, t["muted"], anchor="middle")
        return svg(410, 186, body, f"Current streak {current[0]} days, longest streak {longest[0]} days")
    both("streak", draw)


def languages_card():
    path = DATA / "languages.json"
    token = os.environ.get("STATS_TOKEN")
    if token:
        nodes = graphql(token, f'{{user(login:"{USER}"){{repositories(first:100,ownerAffiliations:OWNER,isFork:false)'
                               '{nodes{languages(first:20){nodes{name}}}}}}')["user"]["repositories"]["nodes"]
        count = Counter(l["name"] for r in nodes for l in r["languages"]["nodes"])
        repos = sum(1 for r in nodes if r["languages"]["nodes"])
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"date": str(date.today()), "repositories": repos,
                                    "languages": dict(count.most_common(6))}, indent=1) + "\n", encoding="utf-8")
    d = json.loads(path.read_text(encoding="utf-8"))
    when = date.fromisoformat(d["date"])
    top = sorted(d["languages"].items(), key=lambda kv: (-kv[1], kv[0]))[:5]

    def draw(t):
        body = card(410, 186, t) + heading(t, "Top languages", f"repos using each, {when:%b %Y}")
        for i, (name, n) in enumerate(top):
            y = 62 + i * 25
            body += text(22, y + 4, name, 13, t["text"], 500)
            body += f'<rect x="112" y="{y - 5}" width="215" height="9" rx="4.5" fill="{t["chip"]}"/>'
            body += f'<rect x="112" y="{y - 5}" width="{215 * n / d["repositories"]:.0f}" height="9" rx="4.5" fill="{t["blue"]}"/>'
            body += text(388, y + 4, f"{n} of {d['repositories']}", 12, t["muted"], anchor="end")
        return svg(410, 186, body, "Languages by repository count: " + ", ".join(f"{a} {n}" for a, n in top))
    both("languages", draw)


ICONS = {  # simple line icons on a 24 px grid
    "Pull Shark": "M6 8v8M6 5a1.5 1.5 0 1 0 .01 0M6 16a1.5 1.5 0 1 0 .01 3M18 16a1.5 1.5 0 1 0 .01 3M18 16V9a3 3 0 0 0-3-3h-4m2-3l-3 3l3 3",
    "Pair Extraordinaire": "M8 5a3 3 0 1 0 .01 0M16 5a3 3 0 1 0 .01 0M3 19c0-4 2-6 5-6s4 2 4 6c0-4 1-6 4-6s5 2 5 6",
    "YOLO": "M13 3L5 14h6l-1 7l8-11h-6z",
}


def achievements_card():
    """There is no API for achievements, so read the public page and keep the last good list."""
    path = DATA / "achievements.json"
    try:
        req = urllib.request.Request(f"https://github.com/{USER}?tab=achievements", headers={"User-Agent": "Mozilla/5.0"})
        page = urllib.request.urlopen(req, timeout=30).read().decode()
        names = sorted(set(re.findall(r'alt="Achievement: ([^"]{1,40})"', page)))
    except OSError:
        names = []
    if names:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(names) + "\n", encoding="utf-8")
    else:
        names = json.loads(path.read_text(encoding="utf-8"))
    shown = names[:4]

    def draw(t):
        body = card(410, 186, t) + heading(t, "Achievements", f"{len(names)} unlocked")
        step = 366 / len(shown)
        for i, n in enumerate(shown):
            x, c = 22 + step * (i + .5), t[("blue", "purple", "green")[i % 3]]
            body += f'<path d="M{x:.1f} 56l31 18v36l-31 18l-31-18v-36z" fill="{t["chip"]}" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>'
            icon = ICONS.get(n, "M12 4l2.5 5.2l5.7.7l-4.2 3.9l1.1 5.7l-5.1-2.8l-5.1 2.8l1.1-5.7L3.8 9.9l5.7-.7z")
            body += (f'<path d="{icon}" transform="translate({x - 15:.1f} 77) scale(1.25)" fill="none" stroke="{c}" '
                     'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
            for j, word in enumerate(n.split(" ", 1)):
                body += text(round(x, 1), 148 + j * 17, word, 13, t["text"], 600, "middle")
        return svg(410, 186, body, "GitHub achievements: " + ", ".join(names))
    both("achievements", draw)


def snake(weeks, levels, w, t):
    """Sweeps the grid column by column, eats every contribution, returns below the grid."""
    cols = len(weeks)
    pitch = (w - 40) / cols
    size, x0, y0 = pitch * .8, 20, 52
    at = lambda c, r: (x0 + (c + .5) * pitch, y0 + (r + .5) * pitch)
    path = [(c, r) for c in range(cols) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))]
    if cols % 2 == 0:
        path += [(cols, 0)] + [(cols, r) for r in range(1, 8)]
    path += [(c, 7) for c in range(cols - 1 if cols % 2 else cols - 1, -2, -1)] + [(-1, r) for r in range(6, -1, -1)]
    steps, seconds = len(path), 24 if cols > 30 else 16
    style = f".c{{animation:{seconds}s linear infinite}}"
    body = card(w, h := round(y0 + 8 * pitch + 14), t)
    body += text(20, 32, "Contribution snake", 16, t["text"], 700)
    order = {cell: i for i, cell in enumerate(path)}
    for c, week in enumerate(weeks):
        for r, n in week:
            x, y = at(c, r)
            box = f'x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size * .22:.1f}"'
            level = levels(n)
            if not level:
                body += f'<rect {box} fill="{t["ramp"][0]}"/>'
                continue
            p = order[(c, r)] / steps * 100
            key = f"k{c}_{r}"
            style += (f"@keyframes {key}{{0%,{p:.2f}%{{fill:{t['ramp'][level]}}}{p + .15:.2f}%,97%{{fill:{t['ramp'][0]}}}"
                      f"100%{{fill:{t['ramp'][level]}}}}}")
            body += f'<rect class="c" style="animation-name:{key}" {box} fill="{t["ramp"][level]}"/>'
    corners = [i for i in range(steps) if i in (0, steps - 1) or
               (path[i][0] - path[i-1][0], path[i][1] - path[i-1][1]) != (path[i+1][0] - path[i][0], path[i+1][1] - path[i][1])]
    frames = "".join("{:.2f}%{{transform:translate({:.1f}px,{:.1f}px)}}".format(i / steps * 100, *at(*path[i])) for i in corners)
    frames += "100%{{transform:translate({:.1f}px,{:.1f}px)}}".format(*at(*path[0]))
    style += f"@keyframes go{{{frames}}}.s{{animation:go {seconds}s linear infinite}}"
    for k in range(5, -1, -1):
        s = size * (1.05 - k * .1)
        eye = (f'<circle cx="{-s * .18:.1f}" cy="{-s * .1:.1f}" r="{s * .11:.1f}" fill="#0F172A"/>'
               f'<circle cx="{s * .18:.1f}" cy="{-s * .1:.1f}" r="{s * .11:.1f}" fill="#0F172A"/>') if k == 0 else ""
        body += (f'<g class="s" style="animation-delay:{(k - 6) * seconds / steps:.3f}s"><rect x="{-s / 2:.1f}" y="{-s / 2:.1f}" '
                 f'width="{s:.1f}" height="{s:.1f}" rx="{s * .32:.1f}" fill="{GREEN}"/>{eye}</g>')
    defs = f'<clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
    return svg(w, h, f'<g clip-path="url(#r)">{body}</g>', "Snake eating the contribution calendar", style, defs)


def activity(weeks, starts, w, t):
    totals = [sum(n for _, n in week) for week in weeks]
    h, left, right, top, base = 230, 48, w - 20, 62, 190
    peak = max(totals) or 1
    unit = next(u for u in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 5000) if peak / u <= 4)
    ceiling = unit * -(-peak // unit)
    X = lambda i: left + (right - left) * i / (len(totals) - 1)
    Y = lambda v: base - (base - top) * v / ceiling
    body = card(w, h, t) + text(20, 34, "Weekly contributions", 16, t["text"], 700)
    for v in range(0, ceiling + 1, unit):
        body += f'<path d="M{left} {Y(v):.1f}H{right}" stroke="{t["line"]}"/>' + text(left - 8, round(Y(v) + 4, 1), v, 12, t["muted"], anchor="end")
    line = "L".join(f"{X(i):.1f} {Y(v):.1f}" for i, v in enumerate(totals))
    body += f'<path d="M{left} {base}L{line}L{right} {base}z" fill="url(#a)"/>'
    body += f'<path class="l" pathLength="1" d="M{line}" fill="none" stroke="{t["blue"]}" stroke-width="2.5" stroke-linejoin="round"/>'
    last, seen = -99, None
    for i, d in enumerate(starts):
        if d.month != seen and X(i) - last > 44 and X(i) < right - 14:
            body += text(round(X(i), 1), 212, f"{d:%b}", 12, t["muted"])
            last = X(i)
        seen = d.month
    i = totals.index(max(totals))
    side = "end" if X(i) > w / 2 else "start"
    body += f'<circle cx="{X(i):.1f}" cy="{Y(peak):.1f}" r="4.5" fill="{t["green"]}" stroke="{t["bg"]}" stroke-width="2"/>'
    body += text(round(X(i) + (-10 if side == "end" else 10), 1), round(Y(peak) + 4, 1), f"{peak} in one week", 12, t["text"], 600, side)
    defs = (f'<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["purple"]}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{t["blue"]}" stop-opacity=".03"/></linearGradient>')
    style = ".l{stroke-dasharray:1;animation:d 2.5s ease-out both}@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    return svg(w, h, body, f"Weekly contributions, peak {peak}", style, defs)


def calendar3d(weeks, levels, w, t):
    """Oblique view: weeks run gently downhill, weekdays towards the viewer."""
    cols, peak, tall = len(weeks), max(n for week in weeks for _, n in week) or 1, 84
    p = (w - 40) / (cols + 7 * .55)
    ux, uy, vx, vy = p, p * (.14 if cols > 30 else .2), -p * .55, p * .5
    x0, y0 = 20 - 7 * vx, 52 + tall
    h = round(y0 + cols * uy + 7 * vy + 18)
    body = card(w, h, t) + text(20, 34, "3D contribution calendar", 16, t["text"], 700)
    shade = lambda c, f: "#" + "".join(f"{int(int(c[i:i+2], 16) * f):02x}" for i in (1, 3, 5))
    g = .86
    U, V = (ux * g, uy * g), (vx * g, vy * g)
    for c, week in enumerate(weeks):
        for r, n in week:
            x, y = x0 + c * ux + r * vx, y0 + c * uy + r * vy
            z = 3 + (n / peak) ** .5 * tall if n else 0
            col = t["ramp"][levels(n)]
            if z:
                body += (f'<path fill="{shade(col, .82)}" d="M{x+V[0]:.1f} {y+V[1]-z:.1f}l{U[0]:.1f} {U[1]:.1f}v{z:.1f}l{-U[0]:.1f} {-U[1]:.1f}z"/>'
                         f'<path fill="{shade(col, .66)}" d="M{x+U[0]:.1f} {y+U[1]-z:.1f}l{V[0]:.1f} {V[1]:.1f}v{z:.1f}l{-V[0]:.1f} {-V[1]:.1f}z"/>')
            body += (f'<path fill="{col}" d="M{x:.1f} {y-z:.1f}l{U[0]:.1f} {U[1]:.1f}l{V[0]:.1f} {V[1]:.1f}l{-U[0]:.1f} {-U[1]:.1f}z"/>')
    return svg(w, h, body, "3D contribution calendar")


def main():
    user = graphql(os.environ["GITHUB_TOKEN"], f'{{user(login:"{USER}"){{repositories(privacy:PUBLIC,ownerAffiliations:OWNER){{totalCount}}'
                   'contributionsCollection{contributionCalendar{weeks{contributionDays{date weekday contributionCount}}}}}}')["user"]
    raw = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(date.fromisoformat(d["date"]), d["contributionCount"]) for week in raw for d in week["contributionDays"]]
    weeks = [[(d["weekday"], d["contributionCount"]) for d in week["contributionDays"]] for week in raw]
    starts = [date.fromisoformat(week["contributionDays"][0]["date"]) for week in raw]
    active = sorted(n for _, n in days if n) or [1]
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)]
    levels = lambda n: 0 if not n else 1 + sum(n >= c for c in cuts)

    stats_card(days, user)
    streak_card(days)
    languages_card()
    achievements_card()
    for suffix, w, k in (("", 860, len(weeks)), ("-mobile", 400, 26)):
        both("snake" + suffix, lambda t: snake(weeks[-k:], levels, w, t))
        both("activity" + suffix, lambda t: activity(weeks[-k:], starts[-k:], w, t))
        both("calendar3d" + suffix, lambda t: calendar3d(weeks[-k:], levels, w, t))


if __name__ == "__main__":
    main()
