"""Shared design system for every SVG on the profile. Standard library only.

Look: black glass instrument panels, razor-thin luminous lines, a cool teal key light
and a single warm ember signal, graded like a film still.

Text is drawn as vector outlines (see typeface.json) because GitHub renders README
images in a sandbox that blocks web fonts: outlines look identical on every device.
Both design/build_assets.py (static art) and scripts/generate_activity.py (daily
analytics run by GitHub Actions) import this module, so the two always match.
"""
import base64
import json
import re
from html import escape
from pathlib import Path

# --------------------------------------------------------------------------- palette
PAL = dict(
    void='#02060b', deep='#05141f', glass='#081c29', line='#14323f', rim='#1f4a5c',
    teal='#2de2d0', ice='#c4fbff', azure='#3b9cff', violet='#9a86ff', lilac='#cfc6ff',
    ember='#ff8a3c', amber='#ffc247', rose='#ff5c93', lime='#a6f06a',
    text='#e9f6ff', soft='#b6cbd9', mute='#7b93a6', dim='#4a6578',
)
LEVELS = ['#0b2230', '#0f5f6e', '#12a0a8', '#2de2d0', '#d6fffb']   # contribution intensity
LANG_COLORS = ['#2de2d0', '#3b9cff', '#9a86ff', '#ff8a3c', '#ffc247', '#a6f06a', '#ff5c93']

HERE = Path(__file__).resolve().parent
ART_DIR = HERE.parent / 'design' / 'backdrops'

# --------------------------------------------------------------------------- typeface
_DATA = json.loads((HERE / 'typeface.json').read_text(encoding='utf-8'))
_UPM = _DATA['upm']
_FACES = _DATA['faces']
_TOKEN = re.compile(r'[MLQCZ]|-?\d+(?:\.\d+)?')
_PARSED = {}
_FALLBACK = ('ui', 'mono', 'disp')


def n(v):
    """Compact number formatting for path data."""
    s = f'{v:.1f}'
    return s[:-2] if s.endswith('.0') else s


def _glyph(face, ch):
    """Return (advance, parsed outline) for a character, falling back across faces."""
    for name in (face,) + _FALLBACK:
        f = _FACES[name]
        if ch in f['adv']:
            key = (name, ch)
            if key not in _PARSED:
                d = f['d'].get(ch)
                _PARSED[key] = (f['adv'][ch], _TOKEN.findall(d) if d else [])
            return _PARSED[key]
    return _glyph(face, ' ')


def width(text, size, face='ui', tracking=0.0):
    """Rendered width of a string in px."""
    if not text:
        return 0.0
    k = size / _UPM
    return sum(_glyph(face, c)[0] * k + tracking for c in text) - tracking


def cap_height(size, face='ui'):
    return _FACES[face]['cap'] * size / _UPM


def outline(text, x, y, size, face='ui', anchor='start', tracking=0.0):
    """Path data for text with its baseline at y."""
    k = size / _UPM
    if anchor != 'start':
        w = width(text, size, face, tracking)
        x -= w / 2 if anchor == 'middle' else w
    out = []
    cx = x
    for ch in text:
        adv, toks = _glyph(face, ch)
        i = 0
        while i < len(toks):
            t = toks[i]; i += 1
            if t == 'Z':
                out.append('Z'); continue
            cnt = {'M': 2, 'L': 2, 'Q': 4, 'C': 6}[t]
            nums = toks[i:i + cnt]; i += cnt
            pts = []
            for j in range(0, cnt, 2):
                pts.append(n(cx + float(nums[j]) * k)); pts.append(n(y - float(nums[j + 1]) * k))
            out.append(t + ' '.join(pts))
        cx += adv * k + tracking
    return ''.join(out)


def run(text, x, y, size, face='ui', fill=None, anchor='start', tracking=0.0, attrs=''):
    """A <path> that draws `text`. `fill` may be a colour or a url(#gradient)."""
    f = f' fill="{fill}"' if fill else ''
    a = f' {attrs}' if attrs else ''
    return f'<path d="{outline(text, x, y, size, face, anchor, tracking)}"{f}{a}/>'


# --------------------------------------------------------------------------- shapes
def chamfer(x, y, w, h, c=14, cut=('tr', 'bl')):
    """Path of a rectangle with some corners cut at 45 degrees."""
    tl, tr = (c if 'tl' in cut else 0), (c if 'tr' in cut else 0)
    br, bl = (c if 'br' in cut else 0), (c if 'bl' in cut else 0)
    pts = [(x + tl, y), (x + w - tr, y), (x + w, y + tr), (x + w, y + h - br),
           (x + w - br, y + h), (x + bl, y + h), (x, y + h - bl), (x, y + tl)]
    return 'M' + 'L'.join(f'{n(a)} {n(b)}' for a, b in pts) + 'Z'


def brackets(x, y, w, h, length=16, color=None, sw=1.4, opacity=1):
    """Four corner brackets: the viewfinder frame."""
    c = color or PAL['teal']
    L = length
    d = (f'M{n(x)} {n(y + L)}V{n(y)}H{n(x + L)}M{n(x + w - L)} {n(y)}H{n(x + w)}V{n(y + L)}'
         f'M{n(x + w)} {n(y + h - L)}V{n(y + h)}H{n(x + w - L)}M{n(x + L)} {n(y + h)}H{n(x)}V{n(y + h - L)}')
    return (f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="square" '
            f'opacity="{opacity}"/>')


def chip(x, y, label, color=None, size=13, face='ui', pad=12, h=None, fill_opacity=.08, tracking=.3):
    """Glass capsule with outlined text; returns (svg, width)."""
    c = color or PAL['teal']
    tw = width(label, size, face, tracking)
    w = tw + pad * 2
    h = h or size + 13
    ty = y + h / 2 + cap_height(size, face) / 2
    svg = (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" fill="{c}" '
           f'fill-opacity="{fill_opacity}" stroke="{c}" stroke-opacity=".45"/>'
           + run(label, x + pad, ty, size, face, c, tracking=tracking))
    return svg, w


def seeded(seed):
    """Tiny deterministic PRNG so generated art is stable between runs."""
    state = [seed & 0x7fffffff or 1]

    def rnd():
        state[0] = (state[0] * 1103515245 + 12345) & 0x7fffffff
        return state[0] / 0x7fffffff
    return rnd


# --------------------------------------------------------------------------- raster assets
_B64 = {}


def data_uri(name, mime):
    """Embed a committed raster from design/backdrops/ as a data: URI (cached)."""
    if name not in _B64:
        p = ART_DIR / name
        _B64[name] = (f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()) if p.is_file() else ''
    return _B64[name]


# --------------------------------------------------------------------------- document
def defs(extra=''):
    P = PAL
    return (
        '<defs>'
        f'<linearGradient id="acc" x1="0" x2="1"><stop stop-color="{P["ice"]}"/>'
        f'<stop offset=".38" stop-color="{P["teal"]}"/><stop offset="1" stop-color="{P["azure"]}"/></linearGradient>'
        f'<linearGradient id="accv" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{P["ice"]}"/>'
        f'<stop offset=".5" stop-color="{P["teal"]}"/><stop offset="1" stop-color="{P["azure"]}"/></linearGradient>'
        f'<linearGradient id="lg" x1="0" x2="1"><stop stop-color="{P["teal"]}" stop-opacity=".95"/>'
        f'<stop offset=".5" stop-color="{P["azure"]}" stop-opacity=".35"/><stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="hot" x1="0" x2="1"><stop stop-color="{P["amber"]}"/>'
        f'<stop offset=".55" stop-color="{P["ember"]}"/><stop offset="1" stop-color="{P["rose"]}"/></linearGradient>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{P["void"]}"/>'
        f'<stop offset=".62" stop-color="{P["deep"]}"/><stop offset="1" stop-color="#0a1426"/></linearGradient>'
        f'<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0c2433" stop-opacity=".92"/>'
        f'<stop offset="1" stop-color="#071622" stop-opacity=".94"/></linearGradient>'
        f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{P["teal"]}" stop-opacity=".85"/>'
        f'<stop offset=".45" stop-color="{P["rim"]}" stop-opacity=".55"/><stop offset="1" stop-color="{P["violet"]}" stop-opacity=".55"/></linearGradient>'
        f'<radialGradient id="halo"><stop stop-color="{P["teal"]}" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="{P["teal"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="halo2"><stop stop-color="{P["violet"]}" stop-opacity=".34"/>'
        f'<stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="halo3"><stop stop-color="{P["ember"]}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{P["ember"]}" stop-opacity="0"/></radialGradient>'
        '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="glow2" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1" '
        f'fill="{P["rim"]}" fill-opacity=".55"/></pattern>'
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" '
        'fill="#fff" fill-opacity=".028"/></pattern>'
        f'{extra}</defs>'
    )


# SMIL cannot be switched off from CSS, so animated groups come in pairs: `.rm-m` (moving)
# is hidden and `.rm-s` (still frame) is shown when the viewer prefers reduced motion.
REDUCED_MOTION = ('.rm-s{display:none}@media(prefers-reduced-motion:reduce){*{animation:none!important}'
                  '.rm-m{display:none}.rm-s{display:inline}}')


def card(w, h, c=18, cut=('tr', 'bl'), stroke=None, grid=True, scan=True, edge=True):
    """Black-glass plate: gradient body, dot matrix, scanlines, luminous rim."""
    d = chamfer(1, 1, w - 2, h - 2, c, cut)
    s = f'<path d="{d}" fill="url(#bg)"/>'
    if grid:
        s += f'<path d="{d}" fill="url(#dots)" opacity=".5"/>'
    if scan:
        s += f'<path d="{d}" fill="url(#scan)"/>'
    s += f'<path d="{d}" fill="none" stroke="{stroke or ("url(#edge)" if edge else PAL["line"])}" stroke-width="1.2"/>'
    return s


def document(w, h, title, body, css='', extra_defs='', desc=''):
    """Wrap a body in a standalone, accessible SVG document."""
    d = f'<desc id="d">{escape(desc)}</desc>' if desc else ''
    lab = 'aria-labelledby="t d"' if desc else 'aria-labelledby="t"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" {lab}><title id="t">{escape(title)}</title>{d}{defs(extra_defs)}'
            f'<style>{css}{REDUCED_MOTION}</style>{body}</svg>')
