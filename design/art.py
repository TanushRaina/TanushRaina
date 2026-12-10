"""Small animated vector illustrations, each drawn around (0, 0) inside roughly +-52px.

Every function returns (svg_fragment, css). Wrap the fragment in
<g transform="translate(cx cy) scale(s)"> to place it. All motion is CSS, so it respects
prefers-reduced-motion (the shared stylesheet turns animations off).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from hud import PAL, n, seeded  # noqa: E402

KF_SPIN = '@keyframes spin{to{transform:rotate(360deg)}}@keyframes spinr{to{transform:rotate(-360deg)}}'


def shield(c=PAL['teal']):
    body = (
        f'<circle r="50" fill="none" stroke="{c}" stroke-opacity=".28" stroke-dasharray="2 7"/>'
        f'<circle r="38" fill="none" stroke="{c}" stroke-opacity=".18"/>'
        f'<g class="sh-sweep"><path d="M0 0L50 0A50 50 0 0 0 35.4 -35.4Z" fill="{c}" fill-opacity=".22"/>'
        f'<path d="M0 0H50" stroke="{c}" stroke-width="1.5"/></g>'
        f'<path d="M0 -27L23 -18V4C23 16 12 24 0 29C-12 24 -23 16 -23 4V-18Z" fill="#071022" fill-opacity=".85" '
        f'stroke="{c}" stroke-width="2.2" stroke-linejoin="round" filter="url(#glow)"/>'
        f'<path class="sh-check" d="M-9 1L-2 8L11 -7" fill="none" stroke="{PAL["ice"]}" stroke-width="3" '
        f'stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>'
    )
    css = (KF_SPIN + '.sh-sweep{animation:spin 4.5s linear infinite}'
           '.sh-check{stroke-dasharray:100;animation:shchk 4.5s ease-in-out infinite}'
           '@keyframes shchk{0%{stroke-dashoffset:100}30%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:100}}')
    return body, css


def droplet(c=PAL['azure']):
    d = 'M0 -36C-9 -14 -26 -3 -26 14A26 26 0 0 0 26 14C26 -3 9 -14 0 -36Z'
    w1 = 'M-60 12' + ''.join(f'Q{-45 + i * 30} {2 if i % 2 == 0 else 22} {-30 + i * 30} 12' for i in range(0, 5))
    body = (
        '<clipPath id="dr-clip"><path d="' + d + '"/></clipPath>'
        f'<circle class="dr-rip" r="14" cy="38" fill="none" stroke="{c}" stroke-width="1.4"/>'
        f'<circle class="dr-rip dr-rip2" r="14" cy="38" fill="none" stroke="{c}" stroke-width="1.4"/>'
        f'<path d="{d}" fill="{c}" fill-opacity=".12"/>'
        f'<g clip-path="url(#dr-clip)"><g class="dr-wave"><path d="{w1}V60H-60Z" fill="{c}" fill-opacity=".45"/></g>'
        f'<g class="dr-wave dr-wave2"><path d="{w1}V60H-60Z" fill="{PAL["teal"]}" fill-opacity=".35" '
        f'transform="translate(0 5)"/></g></g>'
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round" filter="url(#glow)"/>'
        f'<path d="M-13 14Q-10 22 -2 24" fill="none" stroke="{PAL["ice"]}" stroke-opacity=".7" stroke-width="2" stroke-linecap="round"/>'
    )
    css = ('.dr-wave{animation:drw 3.2s linear infinite}.dr-wave2{animation-duration:4.6s;animation-direction:reverse}'
           '@keyframes drw{to{transform:translateX(-60px)}}'
           '.dr-rip{transform-box:fill-box;transform-origin:center;animation:drr 3.2s ease-out infinite;opacity:0}'
           '.dr-rip2{animation-delay:1.6s}@keyframes drr{0%{transform:scale(.2);opacity:.8}100%{transform:scale(2.4);opacity:0}}')
    return body, css


def storm(c=PAL['violet']):
    body = (
        f'<circle r="50" fill="none" stroke="{c}" stroke-opacity=".22" stroke-dasharray="2 7" class="st-ring"/>'
        f'<g transform="scale(3.1) translate(-12 -12)" fill="none" stroke="{c}" stroke-width=".95" '
        f'stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">'
        '<path d="M19 16.9A5 5 0 0 0 18 7h-1.26a8 8 0 1 0-11.62 9"/>'
        f'<polyline class="st-bolt" points="13 11 9 17 15 17 11 23" stroke="{PAL["amber"]}"/></g>'
        f'<g stroke="{PAL["teal"]}" stroke-width="2" stroke-linecap="round" opacity=".8">'
        '<path class="st-r st-r1" d="M-22 30l-3 8"/><path class="st-r st-r2" d="M-8 34l-3 8"/>'
        '<path class="st-r st-r3" d="M20 30l-3 8"/></g>'
    )
    css = (KF_SPIN + '.st-ring{animation:spin 30s linear infinite}'
           '.st-bolt{animation:stb 2.8s steps(1) infinite}@keyframes stb{0%,60%,64%,70%,100%{opacity:1}62%,67%{opacity:.15}}'
           '.st-r{animation:str 1.4s linear infinite;opacity:0}.st-r2{animation-delay:-.45s}.st-r3{animation-delay:-.9s}'
           '@keyframes str{0%{transform:translate(4px,-8px);opacity:0}30%{opacity:.9}100%{transform:translate(-4px,8px);opacity:0}}')
    return body, css


def book(c=PAL['lime']):
    rnd = seeded(7)
    nodes = [(-30, -34), (-10, -44), (12, -36), (30, -46), (0, -24)]
    edges = [(0, 1), (1, 2), (2, 3), (1, 4), (2, 4), (0, 4)]
    net = ''.join(f'<path d="M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" stroke="{c}" stroke-opacity=".45"/>'
                  for a, b in edges)
    net += ''.join(f'<circle class="bk-n" style="animation-delay:{-i * .55:.2f}s" cx="{x}" cy="{y}" r="3.2" fill="{c}"/>'
                   for i, (x, y) in enumerate(nodes))
    lines = ''.join(f'<path d="M{-27} {y}Q{-16} {y - 3} {-5} {y}M{5} {y}Q{16} {y - 3} {27} {y}" stroke="{c}" stroke-opacity=".4"/>'
                    for y in (-3, 5, 13, 21))
    body = (
        f'<g fill="none" stroke-width="1.4" stroke-linecap="round">{net}</g>'
        f'<g fill="#071022" fill-opacity=".85" stroke="{c}" stroke-width="2.2" stroke-linejoin="round" filter="url(#glow)">'
        '<path d="M0 -10C-10 -16 -26 -15 -36 -10V28C-26 23 -10 22 0 28Z"/>'
        '<path d="M0 -10C10 -16 26 -15 36 -10V28C26 23 10 22 0 28Z"/></g>'
        f'<g fill="none" stroke-width="1.6" stroke-linecap="round">{lines}</g>'
    )
    css = '.bk-n{transform-box:fill-box;transform-origin:center;animation:bkn 2.6s ease-in-out infinite}@keyframes bkn{50%{transform:scale(1.7);opacity:.55}}'
    return body, css


def _gear(teeth, r_out, r_in, hole, c, cls, cx, cy):
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        step = 2 * math.pi / teeth
        for off, r in ((-.28, r_in), (-.16, r_out), (.16, r_out), (.28, r_in)):
            pts.append((r * math.cos(a + off * step * 1.9), r * math.sin(a + off * step * 1.9)))
    d = 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in pts) + 'Z'
    d += f'M{hole} 0A{hole} {hole} 0 1 0 {-hole} 0A{hole} {hole} 0 1 0 {hole} 0Z'
    return (f'<g transform="translate({cx} {cy})"><g class="{cls}"><path d="{d}" fill="{c}" fill-opacity=".14" '
            f'fill-rule="evenodd" stroke="{c}" stroke-width="2" stroke-linejoin="round" filter="url(#glow)"/></g></g>')


def gears(c=PAL['ember']):
    body = (_gear(10, 27, 21, 8, c, 'gr-a', -13, 8) + _gear(7, 18, 13, 5.5, PAL['violet'], 'gr-b', 22, -15))
    css = KF_SPIN + '.gr-a{animation:spin 14s linear infinite}.gr-b{animation:spinr 10s linear infinite}'
    return body, css


def chart(c=PAL['teal']):
    rnd = seeded(11)
    candles = ''
    ys = [10, -2, 6, -12, -6, -20, -30]
    line = ''
    for i, y in enumerate(ys):
        x = -40 + i * 13
        hh = 10 + rnd() * 8
        up = i == 0 or ys[i] < ys[i - 1]
        col = c if up else PAL['ember']
        candles += (f'<path d="M{x} {y - hh - 5}V{y + hh + 5}" stroke="{col}" stroke-opacity=".5"/>'
                    f'<rect x="{x - 3.5}" y="{y - hh / 2}" width="7" height="{n(hh)}" rx="1.5" fill="{col}" fill-opacity=".35" '
                    f'stroke="{col}"/>')
        line += f'{"M" if i == 0 else "L"}{x} {y}'
    body = (
        f'<path d="M-48 -42V40H50" fill="none" stroke="{PAL["dim"]}" stroke-width="1.4" stroke-linecap="round"/>'
        f'<g stroke-width="1.4">{candles}</g>'
        f'<path class="ch-line" d="{line}" fill="none" stroke="{PAL["ice"]}" stroke-width="2.4" stroke-linecap="round" '
        f'stroke-linejoin="round" pathLength="100" filter="url(#glow)"/>'
    )
    css = ('.ch-line{stroke-dasharray:100;animation:chl 4.5s ease-in-out infinite}'
           '@keyframes chl{0%{stroke-dashoffset:100}55%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}')
    return body, css


def rocket(c=PAL['amber']):
    body = (
        f'<path d="M-46 36Q-30 -30 36 -42" fill="none" stroke="{PAL["azure"]}" stroke-opacity=".5" stroke-width="1.6" '
        f'stroke-dasharray="2 6" class="rk-trail" stroke-linecap="round"/>'
        f'<circle cx="-46" cy="36" r="3" fill="{PAL["azure"]}"/>'
        '<g transform="translate(6 2) rotate(38)"><g class="rk-fly">'
        f'<path class="rk-flame" d="M-5 20Q0 46 5 20Z" fill="{c}" filter="url(#glow)"/>'
        f'<path d="M0 -34C11 -22 11 6 8 20H-8C-11 6 -11 -22 0 -34Z" fill="#071022" fill-opacity=".9" stroke="{PAL["ice"]}" '
        f'stroke-width="2.2" stroke-linejoin="round" filter="url(#glow)"/>'
        f'<path d="M-8 8L-19 26L-8 20ZM8 8L19 26L8 20Z" fill="{PAL["teal"]}" fill-opacity=".35" stroke="{PAL["teal"]}" '
        f'stroke-width="1.6" stroke-linejoin="round"/>'
        f'<circle cy="-12" r="4.6" fill="{PAL["teal"]}" fill-opacity=".35" stroke="{PAL["ice"]}" stroke-width="1.6"/></g></g>'
    )
    css = ('.rk-trail{animation:rkt 1.2s linear infinite}@keyframes rkt{to{stroke-dashoffset:-16}}'
           '.rk-fly{animation:rkf 2.4s ease-in-out infinite alternate}@keyframes rkf{to{transform:translate(2px,-6px)}}'
           '.rk-flame{transform-box:fill-box;transform-origin:50% 0;animation:rkl .18s ease-in-out infinite alternate}'
           '@keyframes rkl{to{transform:scaleY(.65)}}')
    return body, css


def core(c=PAL['teal']):
    """Holographic wireframe sphere with orbiting rings."""
    rings = ''.join(
        f'<ellipse class="co-m" style="animation-delay:{-i * 1.2:.1f}s" rx="40" ry="40" fill="none" stroke="{c}" stroke-opacity=".55"/>'
        for i in range(5))
    lats = ''.join(f'<ellipse cy="{y}" rx="{n(math.sqrt(1600 - y * y))}" ry="{n(math.sqrt(1600 - y * y) * .26)}" '
                   f'fill="none" stroke="{PAL["azure"]}" stroke-opacity=".38"/>' for y in (-26, 0, 26))
    body = (
        f'<circle r="58" fill="url(#halo)"/><circle r="56" fill="none" stroke="{PAL["dim"]}" stroke-dasharray="2 8"/>'
        f'<g class="co-orbit"><ellipse rx="56" ry="18" transform="rotate(-24)" fill="none" stroke="{PAL["violet"]}" '
        f'stroke-opacity=".65"/><circle cx="52" cy="-23" r="4" fill="{PAL["lilac"]}" transform="rotate(0)"/></g>'
        f'<circle r="40" fill="#08142c" fill-opacity=".7"/>{rings}{lats}'
        f'<circle r="40" fill="none" stroke="{c}" stroke-width="1.6" filter="url(#glow)"/>'
        f'<circle r="5" fill="{PAL["ice"]}" filter="url(#glow2)"/>'
    )
    css = (KF_SPIN + '.co-orbit{animation:spin 16s linear infinite}'
           '.co-m{animation:com 6s linear infinite}@keyframes com{0%{transform:scaleX(1)}50%{transform:scaleX(-1)}100%{transform:scaleX(1)}}')
    return body, css


ILLUSTRATIONS = {'shield': shield, 'droplet': droplet, 'storm': storm, 'book': book,
                 'gears': gears, 'chart': chart, 'rocket': rocket, 'core': core}
