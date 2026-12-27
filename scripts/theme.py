"""Shared palette and SVG helpers. Standard library only."""
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT = "'Segoe UI',-apple-system,BlinkMacSystemFont,Roboto,Helvetica,Arial,sans-serif"

NAVY, BLUE, PURPLE, GREEN = "#0F172A", "#2563EB", "#7C3AED", "#22C55E"

THEMES = {
    "dark": dict(bg=NAVY, line="#27364F", text="#F1F5F9", muted="#A3B1C6", blue="#60A5FA",
                 purple="#A78BFA", green="#4ADE80", chip="#1E293B",
                 ramp=["#1E293B", "#1E40AF", "#2563EB", "#7C3AED", "#C4B5FD"]),
    "light": dict(bg="#FFFFFF", line="#D5DDEA", text=NAVY, muted="#52617A", blue=BLUE,
                  purple=PURPLE, green="#15803D", chip="#EEF2FF",
                  ramp=["#E8EDF5", "#BFDBFE", "#60A5FA", "#2563EB", "#5B21B6"]),
}


def text(x, y, s, size=14, fill="#fff", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


def svg(w, h, body, title, style="", defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}" font-family="{FONT}"><title>{escape(title)}</title>'
            f'<style>{style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs>{defs}</defs>{body}</svg>\n')


def card(w, h, t):
    return (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{t["bg"]}" '
            f'stroke="{t["line"]}"/>')


def save(name, content):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
