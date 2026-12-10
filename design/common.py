"""Helpers shared by the static asset builders."""
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'design'))
from hud import PAL, n, width, run, cap_height, data_uri  # noqa: E402,F401


def save(rel, svg):
    """Validate the SVG is well-formed XML, then write it under assets/."""
    ET.fromstring(svg)
    p = ASSETS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg, encoding='utf-8')
    print(f'{rel:42s} {len(svg) / 1024:6.1f} KB')


def wrap_text(text, size, face, max_w, tracking=0.0):
    """Greedy word wrap using real glyph widths."""
    lines, cur = [], ''
    for word in text.split():
        trial = f'{cur} {word}'.strip()
        if cur and width(trial, size, face, tracking) > max_w:
            lines.append(cur); cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def fit(text, base, face, max_w, tracking=0.0, minimum=10):
    """Largest font size <= base that fits max_w."""
    s = base
    while s > minimum and width(text, s, face, tracking) > max_w:
        s -= .5
    return s


def arrow_ne(x, y, s, color, sw=1.6):
    """Small north-east arrow whose top-right tip is at (x, y)."""
    return (f'<path d="M{n(x - s)} {n(y + s)}L{n(x)} {n(y)}M{n(x - s * .75)} {n(y)}H{n(x)}V{n(y + s * .75)}" '
            f'fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def pulse_line(x1, y1, x2, y2, color, cls, delay=0, base_opacity=.25, sw=1):
    """A faint line with a bright pulse travelling along it (stroke-dash animation, no filters)."""
    d = f'M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}'
    return (f'<path d="{d}" stroke="{color}" stroke-opacity="{base_opacity}" stroke-width="{sw}" fill="none"/>'
            f'<path class="{cls}" style="animation-delay:{delay:.2f}s" d="{d}" stroke="{color}" stroke-width="{sw + 1.2}" '
            f'stroke-linecap="round" fill="none" pathLength="100"/>')


PULSE_CSS = ('.pl{stroke-dasharray:6 194;stroke-dashoffset:6;animation:plm 4.5s linear infinite}'
             '@keyframes plm{0%{stroke-dashoffset:6}45%,100%{stroke-dashoffset:-100}}')
