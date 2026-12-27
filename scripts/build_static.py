"""Builds the hand-designed artwork: hero, OZAI showcase, badges, project cards.

Run locally after editing the text below:  python scripts/build_static.py
"""
import math
from theme import BLUE, GREEN, NAVY, PURPLE, THEMES, card, save, svg, text

ROLES = ["Civil Engineer | 25+ Years Experience",
         "Project Control & Digital Transformation",
         "AI Systems & Multi-Agent Orchestration",
         "Engineering Meets Artificial Intelligence"]

BACKDROP = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{NAVY}"/>'
            '<stop offset=".6" stop-color="#17204A"/><stop offset="1" stop-color="#2E1A66"/></linearGradient>')


def pulses(paths, seconds=7):
    out = ""
    for i, points in enumerate(paths):
        d = "M" + " L".join(f"{x} {y}" for x, y in points)
        colour = ["#4ADE80", "#60A5FA", "#C4B5FD"][i % 3]
        out += (f'<circle r="3.2" fill="{colour}"><animateMotion dur="{seconds + i}s" begin="-{i * 1.7:.1f}s" '
                f'repeatCount="indefinite" path="{d}"/></circle>')
    return out


LOOP = 11  # seconds: the train crosses, then its signal runs through the network


def signals(paths):
    out = ""
    for i, points in enumerate(paths):
        d = "M" + " L".join(f"{x} {y}" for x, y in points)
        colour = ["#4ADE80", "#60A5FA", "#C4B5FD"][i % 3]
        t0, t1 = .56 + i * .035, .82 + i * .035
        out += (f'<circle r="3.4" fill="{colour}" opacity="0">'
                f'<animateMotion dur="{LOOP}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" '
                f'keyTimes="0;{t0:.3f};{t1:.3f};1" path="{d}"/>'
                f'<animate attributeName="opacity" dur="{LOOP}s" repeatCount="indefinite" calcMode="discrete" '
                f'values="0;1;0" keyTimes="0;{t0:.3f};{t1:.3f}"/></circle>')
    return out


def train(length):
    """High-speed train facing right, tail at x=0, wheels on y=0."""
    n = length
    out = (f'<path d="M0 0V-20q0-5 5-5H{n-58}C{n-30} -25 {n-9} -13 {n} -4q2 4-5 4Z" fill="url(#train)"/>'
           f'<path d="M0 -6.5H{n-6}" stroke="{BLUE}" stroke-width="2.6"/>'
           f'<path d="M{n-55} -20.5C{n-39} -20 {n-29} -16 {n-22} -12H{n-51}Z" fill="{NAVY}"/>')
    joints = [round((n - 62) / 2)] if n < 180 else [round((n - 62) * k / 3) for k in (1, 2)]
    out += "".join(f'<rect x="{x}" y="-19" width="9" height="6.5" rx="1.6" fill="{NAVY}"/>'
                   for x in range(9, n - 68, 14) if all(abs(x + 4.5 - j) > 7 for j in joints))
    out += "".join(f'<path d="M{j} -24.5V0" stroke="{NAVY}" stroke-width="1.6" opacity=".7"/>' for j in joints)
    return out + '<path d="M-46 -18H-8M-30 -10H-8" stroke="#93C5FD" stroke-width="1.8" opacity=".55" stroke-linecap="round"/>'


def hero(name, w, h, title_lines, size, role_size, left, top, deck, bay, tower, tower_top, reach, cars, layers):
    """A cable-stayed rail bridge whose cables carry on into a neural network."""
    depth = 24
    net = [[(x, y) for y in ys] for x, ys in layers]
    step = (deck - tower_top) * .085
    anchors = [(tower, round(tower_top + 10 + i * step, 1)) for i in range(5)]

    def lines(pairs, colour, width, opacity):
        d = "".join(f"M{a[0]} {a[1]}L{b[0]} {b[1]}" for a, b in pairs)
        return f'<path d="{d}" stroke="{colour}" stroke-width="{width}" opacity="{opacity}" fill="none"/>'

    stays = [(a, (round(tower - reach * (1 - i * .18)), deck)) for i, a in enumerate(anchors)]
    truss = [((x, deck), (x + bay / 2, deck + depth)) for x in range(-bay, tower, bay)]
    truss += [((x + bay / 2, deck + depth), (x + bay, deck)) for x in range(-bay, tower, bay)]
    entry = [(anchors[i % 5], n) for i, n in enumerate(net[0])] + [((tower, deck), n) for n in net[0]]
    routes = [[(tower, deck)] + [l[(k + j) % len(l)] for j, l in enumerate(net)] for k in range(4)]

    body = f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/><g clip-path="url(#frame)">'
    body += lines(stays, "#93C5FD", 1.2, .6) + lines(entry, "#A78BFA", 1.1, .5)
    body += lines([(a, b) for l, r in zip(net, net[1:]) for a in l for b in r], "#A78BFA", 1, .32)
    body += f'<g clip-path="url(#track)">{lines(truss, "#5B8DEF", 1.3, .6)}</g>'
    body += lines([((0, deck), (tower, deck)), ((0, deck + depth), (tower, deck + depth))], "#7FB0FF", 2.2, .95)
    for x in range(tower - 3 * bay, 0, -4 * bay):
        body += f'<path d="M{x-6} {deck+depth+1}h12l-2 {h-deck-depth}h-8z" fill="#5B8DEF" opacity=".5"/>'
    # the train disappears behind the tower, where the network takes over
    body += (f'<g clip-path="url(#track)"><g transform="translate({max(8, tower - reach - cars)} {deck - 2})">'
             f'<g class="train">{train(cars)}</g></g></g>')
    body += (f'<path d="M{tower-3} {tower_top-8}h6l5 {h-tower_top+8}h-16z" fill="#A9C9FF"/>')
    for i, (x, y) in enumerate(p for layer in net for p in layer):
        body += f'<circle class="node" style="animation-delay:-{i * .45:.2f}s" cx="{x}" cy="{y}" r="5" fill="#A78BFA"/>'
    body += signals(routes) + "</g>"

    for i, line in enumerate(title_lines):
        body += text(left, top + i * size * 1.16, line, size, "url(#ink)", 700, extra='letter-spacing="-.5"')
    y = top + (len(title_lines) - 1) * size * 1.16 + role_size + 26
    for i, role in enumerate(ROLES):
        body += text(left, y, role, role_size, "#DBE4F3", 500,
                     extra=f'class="role{" first" if i == 0 else ""}" style="animation-delay:{i * 4 - .5}s"')
    style = (".role{opacity:0;animation:role 16s infinite both}"
             "@keyframes role{0%{opacity:0;transform:translateY(8px)}3%,22%{opacity:1;transform:none}"
             "25%,100%{opacity:0;transform:translateY(-8px)}}"
             f".train{{animation:ride {LOOP}s linear infinite}}@keyframes ride{{0%{{transform:translateX({-cars - 10 - max(8, tower - reach - cars)}px)}}"
             f"62%,100%{{transform:translateX({tower + 50 - max(8, tower - reach - cars)}px)}}}}"
             ".node{animation:glow 3.6s ease-in-out infinite}@keyframes glow{50%{fill:#4ADE80}}"
             "@media(prefers-reduced-motion:reduce){.first{opacity:1}}")
    defs = BACKDROP + (
        f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>'
        f'<clipPath id="track"><rect width="{tower}" height="{h}"/></clipPath>'
        '<linearGradient id="train" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
        '<stop offset="1" stop-color="#C7D8F5"/></linearGradient>'
        f'<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w * .6:.0f}" y2="0" spreadMethod="reflect">'
        '<stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#93C5FD"/>'
        '<stop offset="1" stop-color="#C4B5FD"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" from="0" to="{w * 1.2:.0f}" dur="9s" repeatCount="indefinite"/>'
        "</linearGradient>")
    save(name, svg(w, h, body, "Welcome to Özkan KAÇ's GitHub. " + ". ".join(ROLES), style, defs))


FEATURES = [("Multi-agent management", "31 agents in one organisation"),
            ("Central control panel", "Live terminal overview"),
            ("Department structure", "10 department workspaces"),
            ("Web-based access", "Private, device-verified"),
            ("Task & status tracking", "REQ Ledger, per-agent state"),
            ("System monitoring", "Sessions, quotas, disk")]


def ozai(name, w, h, mobile):
    pad = 24 if mobile else 36
    body = f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>'
    body += text(pad, 66, "OZAI", 44, "#FFFFFF", 800)
    body += text(pad, 98, "Multi-Agent AI Workspace", 20, "#C4B5FD", 600)
    copy = (["AI agents organised like an engineering office:", "departments, owners, status and recovery."] if mobile else
            ["AI agents organised like an engineering office:", "departments, clear owners, visible status and",
             "session recovery, on one always-on machine."])
    for i, line in enumerate(copy):
        body += text(pad, 130 + i * 22, line, 15, "#DBE4F3")

    # 1 hub, 10 departments, 31 agents: the real organisation, drawn to count.
    cx, cy, r1, r2 = (w / 2, 300, 62, 104) if mobile else (680, 128, 58, 98)
    ring = lambda n, r: [(round(cx + r * math.cos(2 * math.pi * i / n - math.pi / 2), 1),
                          round(cy + r * math.sin(2 * math.pi * i / n - math.pi / 2), 1)) for i in range(n)]
    departments, agents = ring(10, r1), ring(31, r2)
    d = "".join(f"M{cx} {cy}L{x} {y}" for x, y in departments)
    d += "".join(f"M{departments[round(i * 10 / 31) % 10][0]} {departments[round(i * 10 / 31) % 10][1]}L{x} {y}"
                 for i, (x, y) in enumerate(agents))
    body += f'<path d="{d}" stroke="#7C8FD9" stroke-width="1" opacity=".5"/>'
    body += "".join(f'<circle class="agent" style="animation-delay:-{i * .37 % 4:.2f}s" cx="{x}" cy="{y}" r="4" fill="#60A5FA"/>'
                    for i, (x, y) in enumerate(agents))
    body += "".join(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="#A78BFA"/>' for x, y in departments)
    body += pulses([[(cx, cy), departments[k], agents[round(k * 3.1)]] for k in (1, 4, 7)], 3)
    body += f'<circle cx="{cx}" cy="{cy}" r="21" fill="{BLUE}" stroke="#93C5FD" stroke-width="1.5"/>'
    body += text(cx, cy + 4.5, "OZAI", 12, "#fff", 700, "middle")

    cols, top, row = (1, 436, 50) if mobile else (3, 262, 62)
    cw = (w - 2 * pad) / cols
    for i, (head, sub) in enumerate(FEATURES):
        x, y = pad + (i % cols) * cw, top + (i // cols) * row
        body += (f'<circle cx="{x + 10}" cy="{y + 10}" r="10" fill="{GREEN}" opacity=".18"/>'
                 f'<path d="M{x + 5.5} {y + 10.5}l3.2 3.2l6-6.6" stroke="#4ADE80" stroke-width="2" fill="none"/>')
        body += text(x + 30, y + 12, head, 15, "#fff", 600) + text(x + 30, y + 31, sub, 13, "#B6C3D9")
    style = ".agent{animation:a 4s ease-in-out infinite}@keyframes a{50%{fill:#4ADE80}}"
    save(name, svg(w, h, body, "OZAI, Multi-Agent AI Workspace. Implemented: " +
                   "; ".join(f"{a} ({b})" for a, b in FEATURES), style, BACKDROP))


BADGES = {
    "engineering": (BLUE, ["SAP", "Power BI", "Excel", "Project Control"]),
    "ai": (PURPLE, ["AI Agents", "Multi-Agent Systems", "AI Automation"]),
    "dev": ("#15803D", ["Python", "TypeScript", "JavaScript", "Shell", "Swift", "HTML", "Astro",
                        "PostgreSQL", "SQLite", "Playwright", "tmux", "Git"]),
}


def slug(s):
    return s.lower().replace(" ", "-")


def width(s, size):
    """Rough advance width; textLength then pins the text to it on every platform."""
    return sum(.30 if c in "iljtfI.,' |·" else .86 if c in "mwMW" else .66 if c.isupper() else .55 for c in s) * size


def badges():
    for colour, names in BADGES.values():
        for n in names:
            tw = round(width(n, 14))
            w = tw + 40
            body = f'<rect width="{w}" height="32" rx="8" fill="{colour}"/>'
            body += '<path d="M13 16l4-4l4 4l-4 4z" fill="#fff" opacity=".9"/>'
            body += text(28, 21, n, 14, "#fff", 600, extra=f'textLength="{tw}"')
            save(f"badges/{slug(n)}.svg", svg(w, 32, body, n))


PROJECTS = [
    ("closed-loop", "REQ Ledger & Closed Loop", "AI SYSTEMS", ["Every request becomes a tracked requirement,", "closed only with evidence and independent QA."],
     ["Python", "SQLite"], "Tested package · private"),
    ("kervanify", "Kervanify", "AI SYSTEMS", ["An AI agent team that finds what you need,", "does the work and delivers the result."],
     ["JavaScript", "Supabase", "Cloudflare"], "Coming soon · kervanify.com"),
    ("life2zero", "Life 2.0 Pipeline", "AI AUTOMATION", ["AI-assisted content production, from", "script and visuals to publishing."],
     ["Python", "Astro", "TypeScript"], "Active development · private"),
    ("ads", "ADS Generator", "ENGINEERING AUTOMATION", ["Builds the document set that justifies an", "abnormally low bid in Turkish public tenders."],
     ["Python", "Excel", "SQLite"], "In use · private"),
    ("ihaleq", "ihaleQ", "ENGINEERING AUTOMATION", ["Matches contractors with Turkish public", "works tenders they can bid on, every morning."],
     ["Python", "SQLite"], "Live"),
    ("metraj-ai", "Metraj AI", "ENGINEERING AUTOMATION", ["Room-by-room quantity takeoff with unit-price", "item checks and formula-driven workbooks."],
     ["Python", "Excel", "AutoCAD"], "Active development · private"),
    ("race", "RACE", "ENGINEERING AUTOMATION", ["Prepares construction tender packages: work", "items, unit prices and official documents."],
     ["Python", "Flask", "SQLite"], "Corporate system · confidential"),
    ("rota", "ROTA", "ENGINEERING AUTOMATION", ["Tracks earthwork haulage with GPS and", "weighbridge data for progress payments."],
     ["GPS", "Weighbridge", "Sensors"], "Corporate system · confidential"),
    ("fund-radar", "Fund Radar", "DATA ANALYSIS", ["Screens and scores Turkish investment", "funds, with automated HTML reports."],
     ["Python", "Playwright"], "Working tool · private"),
    ("kackac", "KaçKaç", "MOBILE APP", ["Football prediction league for groups", "of friends. Support and privacy site."],
     ["iOS", "Supabase"], "Public support site · open"),
]


def projects():
    for key, name, kind, desc, tech, status in PROJECTS:
        for mode, t in THEMES.items():
            w, h = 410, 186
            body = card(w, h, t) + text(22, 32, kind, 11, t["purple"], 700, extra='letter-spacing="1"')
            body += text(22, 60, name, 20, t["text"], 700)
            for i, line in enumerate(desc):
                body += text(22, 86 + i * 20, line, 14, t["muted"])
            x = 22
            for n in tech:
                tw = round(width(n, 12))
                body += f'<rect x="{x}" y="120" width="{tw + 18}" height="23" rx="6" fill="{t["chip"]}"/>'
                body += text(x + 9, 136, n, 12, t["blue"], 600, extra=f'textLength="{tw}"')
                x += tw + 26
            body += f'<circle cx="27" cy="164" r="4" fill="{GREEN}"/>' + text(38, 168.5, status, 13, t["text"], 500)
            save(f"projects/{key}-{mode}.svg", svg(w, h, body, f"{name}: {' '.join(desc)} {', '.join(tech)}. {status}"))


if __name__ == "__main__":
    hero("hero.svg", 860, 300, ["Welcome to", "Özkan KAÇ's GitHub"], 46, 20, 40, 66, 232, 40, 545, 34, 135, 230,
         [(625, [80, 136, 192, 248]), (698, [52, 106, 160, 214, 268]), (768, [80, 136, 192, 248]), (828, [118, 164, 210])])
    hero("hero-mobile.svg", 400, 320, ["Welcome to", "Özkan KAÇ's GitHub"], 36, 17, 22, 56, 262, 32, 226, 176, 80, 140,
         [(275, [196, 236, 276]), (328, [182, 218, 254, 290]), (378, [196, 236, 276])])
    ozai("ozai.svg", 860, 392, False)
    ozai("ozai-mobile.svg", 400, 750, True)
    badges()
    projects()
