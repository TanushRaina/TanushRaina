"""Hero, typing strip, terminal, footer, roadmap, section chapters, nav and connect buttons."""
import math

import art
from common import (ASSETS, PAL, PULSE_CSS, arrow_ne, cap_height, data_uri, fit, n, pulse_line, run, save, width)  # noqa: F401
from hud import brackets, card, chamfer, chip, document, seeded
from lattice import lattice

SPIN = '@keyframes spin{to{transform:rotate(360deg)}}'


def _stars(W, H, seed, count, y0=0, y1=None):
    """Seamless drifting star layer: two copies, shifted by W, scrolled by -W."""
    rnd = seeded(seed)
    y1 = y1 or H
    pts = []
    for _ in range(count):
        x, y, r = rnd() * W, y0 + rnd() * (y1 - y0), .5 + rnd() * 1.1
        pts.append((x, y, r, (PAL['ice'], PAL['teal'], '#fff', PAL['lilac'])[int(rnd() * 4)], .35 + rnd() * .6))
    one = ''.join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c}" fill-opacity="{o:.2f}"/>' for x, y, r, c, o in pts)
    return f'<g>{one}<g transform="translate({W} 0)">{one}</g></g>'


def _ruler(W, y, pitch=12):
    """Film-style tick ruler that scrolls sideways (period = 5 ticks)."""
    d = ''
    for i in range(int(W / pitch) + 7):
        x = i * pitch
        d += f'M{x} {y}v{9 if i % 5 == 0 else 4}'
    return d


# --------------------------------------------------------------------------- hero
def hero():
    W, H = 960, 440
    cx, cy, R = 800, 216, 134
    css = ''
    clip = f'<clipPath id="cc"><path d="{chamfer(1, 1, W - 2, H - 2, 26)}"/></clipPath>'
    lat_m, lat_s, lat_defs = lattice(cx, cy, R)

    # defs
    defs = clip + lat_defs
    defs += (f'<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="560">'
             f'<stop stop-color="{PAL["teal"]}" stop-opacity=".20"/><stop offset="1" stop-color="{PAL["teal"]}" stop-opacity="0"/></radialGradient>'
             f'<linearGradient id="flr" x1="0" x2="1"><stop stop-color="{PAL["teal"]}" stop-opacity="0"/>'
             f'<stop offset=".35" stop-color="{PAL["teal"]}" stop-opacity=".55"/><stop offset=".5" stop-color="#fff"/>'
             f'<stop offset=".65" stop-color="{PAL["azure"]}" stop-opacity=".55"/><stop offset="1" stop-color="{PAL["azure"]}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="shade" x1="0" x2="1"><stop stop-color="#02060b" stop-opacity=".62"/>'
             f'<stop offset=".6" stop-color="#02060b" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="sweep" x1="0" x2="1"><stop stop-color="#fff" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{PAL["ice"]}" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="rulefade" x1="0" x2="1"><stop stop-color="#000"/><stop offset=".18" stop-color="#fff"/>'
             f'<stop offset=".82" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
             f'<mask id="rm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#rulefade)"/></mask>')

    # --- scene ---------------------------------------------------------------------------
    s = f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    uri = data_uri('hero.webp', 'image/webp')
    if uri:
        s += f'<image href="{uri}" width="{W}" height="{H}" preserveAspectRatio="none"/>'
    # drifting stars (three depths)
    for i, (cnt, dur, op) in enumerate(((46, 220, .55), (30, 140, .8), (16, 90, 1))):
        s += f'<g class="dr dr{i}" opacity="{op}">{_stars(W, H, 40 + i, cnt, 6, H - 40)}</g>'
        css += f'.dr{i}{{animation:drift {dur}s linear infinite}}'
    css += f'@keyframes drift{{to{{transform:translateX(-{W}px)}}}}'
    # halos
    s += (f'<circle cx="{cx}" cy="{cy}" r="260" fill="url(#halo)" opacity=".9"/>'
          f'<circle cx="{cx + 60}" cy="{cy + 150}" r="230" fill="url(#halo3)" opacity=".5"/>')
    # instrument ring (cropped by the frame on purpose) and tick ring
    s += (f'<g transform="translate({cx} {cy})"><g class="ring r1"><circle r="188" fill="none" stroke="{PAL["teal"]}" stroke-opacity=".30" '
          f'stroke-width="7" stroke-dasharray="1 8.4"/></g><g class="ring r2"><circle r="168" fill="none" stroke="{PAL["dim"]}" stroke-width="1" stroke-dasharray="3 11"/></g>'
          f'<g class="ring r3"><path d="M-176 0A176 176 0 0 1 0 -176" fill="none" stroke="{PAL["teal"]}" stroke-width="2" stroke-linecap="round" stroke-opacity=".9"/>'
          f'<path d="M176 0A176 176 0 0 1 0 176" fill="none" stroke="{PAL["ember"]}" stroke-width="2" stroke-linecap="round" stroke-opacity=".9"/></g></g>')
    css += (SPIN + '.ring{transform-origin:0 0}.r1{animation:spin 160s linear infinite}.r2{animation:spin 90s linear infinite reverse}'
            '.r3{animation:spin 30s linear infinite}')
    # orbit rings: back arc under the lattice, front arc over it
    def orbit(rx, ry, rot, col, back_op, front_op):
        back = f'M{-rx} 0A{rx} {ry} 0 0 1 {rx} 0'; front = f'M{-rx} 0A{rx} {ry} 0 0 0 {rx} 0'
        return (f'<g transform="translate({cx} {cy}) rotate({rot})"><path d="{back}" fill="none" stroke="{col}" stroke-opacity="{back_op}" stroke-dasharray="2 7"/>'
                f'<path d="{front}" fill="none" stroke="{col}" stroke-opacity="{front_op}" stroke-width="1.3"/></g>')
    s += orbit(228, 56, -22, PAL['teal'], .35, .0) + orbit(190, 120, 64, PAL['azure'], .28, .0)
    # lattice (moving + reduced-motion twin)
    s += f'<g class="rm-m">{lat_m}</g><g class="rm-s">{lat_s}</g>'
    s += orbit(228, 56, -22, PAL['teal'], 0, .75) + orbit(190, 120, 64, PAL['azure'], 0, .5)
    # satellite on the first orbit (SMIL motion, hidden when motion is reduced)
    path = f'M-228 0A228 56 0 1 1 228 0A228 56 0 1 1 -228 0'
    s += (f'<g class="rm-m" transform="translate({cx} {cy}) rotate(-22)"><circle r="9" fill="{PAL["ember"]}" fill-opacity=".25"><animateMotion dur="26s" repeatCount="indefinite" path="{path}"/></circle>'
          f'<circle r="3.2" fill="#fff"><animateMotion dur="26s" repeatCount="indefinite" path="{path}"/></circle></g>')
    # core flare + anamorphic streak
    s += (f'<circle class="core" cx="{cx}" cy="{cy}" r="34" fill="url(#halo)"/><circle class="core" cx="{cx}" cy="{cy}" r="5" fill="#fff"/>'
          f'<ellipse class="fl" cx="{cx}" cy="{cy}" rx="520" ry="1.8" fill="url(#flr)"/>'
          f'<ellipse class="fl fl2" cx="{cx}" cy="{cy}" rx="250" ry="9" fill="url(#flr)" opacity=".16"/>')
    css += ('.core{transform-box:fill-box;transform-origin:center;animation:core 4.2s ease-in-out infinite}@keyframes core{50%{transform:scale(1.35);opacity:.7}}'
            '.fl{transform-box:fill-box;transform-origin:center;animation:fl 8s ease-in-out infinite}.fl2{animation-delay:-3s}'
            '@keyframes fl{0%,100%{transform:scaleX(.82);opacity:.75}50%{transform:scaleX(1);opacity:1}}')
    # lens ghosts along the flare axis
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-opacity="{o}" stroke-width="{sw}"/>'
                 for x, y, r, c, o, sw in ((655, 252, 20, PAL['ember'], .28, 1.2), (606, 270, 9, PAL['teal'], .3, 1), (702, 238, 46, PAL['azure'], .12, 6)))
    # legibility shade for the title block, grain, ruler
    s += f'<rect width="{W}" height="{H}" fill="url(#shade)"/>'
    s += f'<g mask="url(#rm)"><path class="rul" d="{_ruler(W, H - 36)}" stroke="{PAL["mute"]}" stroke-opacity=".38" stroke-width="1"/></g>'
    css += f'.rul{{animation:rul 6s linear infinite}}@keyframes rul{{to{{transform:translateX(-60px)}}}}'
    b = f'<g clip-path="url(#cc)">{s}</g>'

    # --- title block -------------------------------------------------------------------
    nx, ny = 58, 178
    name, nsz, ntr = 'TANUSH RAINA', 50, 3
    nw = width(name, nsz, 'disp', ntr)
    b += (f'<path class="stat" d="" />' if False else '')
    # status
    b += (f'<circle class="blip" cx="{nx + 4}" cy="63" r="3.4" fill="{PAL["teal"]}"/>'
          + run('SYSTEM ONLINE', nx + 18, 67.4, 12.5, 'ui', PAL['mute'], tracking=2.6))
    css += '.blip{animation:blip 2.2s ease-in-out infinite}@keyframes blip{50%{opacity:.2}}'
    # name with a left-to-right reveal led by a bright scan edge
    defs += (f'<clipPath id="nr"><rect class="nrv" x="{nx - 6}" y="{ny - 58}" width="{n(nw + 16)}" height="76"/></clipPath>')
    css += (f'.nrv{{transform-box:fill-box;transform-origin:0 50%;animation:nrv 1.7s cubic-bezier(.7,0,.2,1) .25s both}}@keyframes nrv{{from{{transform:scaleX(0)}}}}'
            f'.nhd{{opacity:0;animation:nhd 1.7s cubic-bezier(.7,0,.2,1) .25s both}}@keyframes nhd{{0%{{transform:translateX(0);opacity:1}}92%{{opacity:1}}100%{{transform:translateX({n(nw)}px);opacity:0}}}}'
            '.g1,.g2{mix-blend-mode:screen;opacity:0}.g1{animation:g1 9s steps(1) 3s infinite}.g2{animation:g2 9s steps(1) 3s infinite}'
            '@keyframes g1{0%,88%,100%{opacity:0;transform:translate(0,0)}89%{opacity:.8;transform:translate(-4px,1px)}91%{opacity:.8;transform:translate(3px,-1px)}93%{opacity:0}}'
            '@keyframes g2{0%,88%,100%{opacity:0;transform:translate(0,0)}90%{opacity:.8;transform:translate(4px,-1px)}92%{opacity:.8;transform:translate(-3px,1px)}94%{opacity:0}}')
    b += (f'<g clip-path="url(#nr)">'
          + run(name, nx, ny, nsz, 'disp', None, tracking=ntr, attrs=f'fill="none" stroke="{PAL["teal"]}" stroke-opacity=".16" stroke-width="7" stroke-linejoin="round"')
          + run(name, nx - 3, ny, nsz, 'disp', PAL['rose'], tracking=ntr, attrs='class="g1"')
          + run(name, nx + 3, ny, nsz, 'disp', PAL['azure'], tracking=ntr, attrs='class="g2"')
          + run(name, nx, ny, nsz, 'disp', 'url(#acc)', tracking=ntr) + '</g>')
    b += f'<rect class="nhd" x="{nx - 6}" y="{ny - 56}" width="3" height="72" fill="url(#sweep)"/>'
    # staged entrances
    def enter(markup, delay):
        nonlocal css
        k = f'e{int(delay * 10)}'
        if f'.{k}{{' not in css:
            css += f'.{k}{{animation:ent .9s cubic-bezier(.2,.8,.2,1) {delay}s both}}'
        return f'<g class="{k}">{markup}</g>'
    css += '@keyframes ent{from{opacity:0;transform:translateX(-18px)}}'
    b += enter(run('Artificial Intelligence & Machine Learning', nx + 1, ny + 52, 27, 'ui', PAL['text'], tracking=.2), 1.1)
    # tags with teal slashes
    x, tags = nx + 1, ''
    for i, word in enumerate(['DATA SCIENCE', 'SOFTWARE', 'AUTOMATION']):
        if i:
            tags += run('/', x, ny + 94, 14, 'ui', PAL['teal'], tracking=2.6); x += width('/', 14, 'ui', 2.6) + 2.6 + 14
        tags += run(word, x, ny + 94, 14, 'ui', PAL['mute'], tracking=2.6)
        x += width(word, 14, 'ui', 2.6) + 2.6 + 14
    b += enter(tags, 1.35)
    tw_ = max(x - nx, 300)
    b += enter(f'<path d="M{nx + 1} {ny + 120}H{n(nx + 1 + tw_)}" stroke="{PAL["rim"]}" stroke-width="1.2"/>'
               f'<path class="scn" d="M{nx + 1} {ny + 120}h90" stroke="url(#acc)" stroke-width="3" stroke-linecap="round"/>', 1.5)
    css += f'.scn{{animation:scn 5s ease-in-out infinite alternate}}@keyframes scn{{to{{transform:translateX({n(tw_ - 90)}px)}}}}'
    # LEARN / BUILD / ITERATE: each word lights up in turn
    words, wx, row = ['LEARN', 'BUILD', 'ITERATE'], nx + 1, ''
    for i, wd in enumerate(words):
        if i:
            row += f'<circle cx="{n(wx + 9)}" cy="{ny + 149}" r="2" fill="{PAL["dim"]}"/>'; wx += 26
        row += (run(wd, wx, ny + 154, 14, 'uib', PAL['mute'], tracking=3.4)
                + run(wd, wx, ny + 154, 14, 'uib', PAL['ember'] if i == 1 else PAL['ice'], tracking=3.4, attrs=f'class="lit" style="animation-delay:{i * 2}s"'))
        wx += width(wd, 14, 'uib', 3.4) + 3.4
    css += '.lit{opacity:0;animation:lit 6s ease-in-out infinite}@keyframes lit{0%,6%{opacity:0}14%,28%{opacity:1}36%,100%{opacity:0}}'
    b += enter(row, 1.65)
    b += brackets(14, 14, W - 28, H - 28, 24, PAL['teal'], 1.4, .5)
    return document(W, H, 'Tanush Raina \u2014 Artificial Intelligence and Machine Learning', b, css, defs,
                    'Cinematic hero banner: a rotating three-dimensional neural lattice with orbiting data packets and a lens flare.')


# --------------------------------------------------------------------------- typing strip
TYPING_LINES = ['Computer Science Engineering Student', 'Aspiring Data Scientist', 'AI & Machine Learning Enthusiast',
                'Building Intelligent Solutions', 'Turning Ideas Into Reality', 'Always Learning. Always Building.']


def typing():
    W, H, T = 960, 64, 30
    X0, SZ = 70, 24
    adv = width('M', SZ, 'mono')
    wl = 100 / len(TYPING_LINES)
    css = ('.ln{opacity:0}.ln0{opacity:1}.cw,.cr{transform-box:fill-box;transform-origin:0 50%}.blink{animation:bl 1s steps(1) infinite}'
           '@keyframes bl{50%{opacity:0}}.sweep{animation:sw 5s linear infinite}@keyframes sw{to{transform:translateX(1160px)}}')
    clips, lines, carets = '', '', ''
    for i, text in enumerate(TYPING_LINES):
        N, full = len(text), len(text) * adv
        s, b_, e = i * wl, i * wl + wl * .42, i * wl + wl * .86
        end = (i + 1) * wl
        kf_w = f'@keyframes cw{i}{{0%{{transform:scaleX(0)}}'
        kf_o = f'@keyframes ln{i}{{0%{{opacity:{1 if i == 0 else 0}}}'
        kf_c = f'@keyframes cr{i}{{0%{{transform:translateX(0);opacity:{1 if i == 0 else 0}}}'
        if i:
            kf_w += f'{s - .01:.2f}%{{transform:scaleX(0)}}'
            kf_o += f'{s - .01:.2f}%{{opacity:0}}{s:.2f}%{{opacity:1}}'
            kf_c += f'{s - .01:.2f}%{{transform:translateX(0);opacity:0}}{s:.2f}%{{transform:translateX(0);opacity:1}}'
        kf_w += f'{b_:.2f}%{{transform:scaleX(1)}}{e:.2f}%{{transform:scaleX(1)}}{end:.2f}%{{transform:scaleX(0)}}100%{{transform:scaleX(0)}}}}'
        kf_o += f'{end - .01:.2f}%{{opacity:1}}{end:.2f}%{{opacity:0}}100%{{opacity:0}}}}'
        kf_c += (f'{b_:.2f}%{{transform:translateX({n(full)}px);opacity:1}}{e:.2f}%{{transform:translateX({n(full)}px);opacity:1}}'
                 f'{end:.2f}%{{transform:translateX(0);opacity:1}}{min(end + .01, 100):.2f}%{{transform:translateX(0);opacity:0}}100%{{opacity:0}}}}')
        css += kf_w + kf_o + kf_c
        css += (f'.cw{i}{{animation:cw{i} {T}s steps({N},end) infinite}}.ln{i}{{animation:ln{i} {T}s linear infinite}}'
                f'.cr{i}{{animation:cr{i} {T}s steps({N},end) infinite}}')
        clips += f'<clipPath id="c{i}"><rect class="cw cw{i}" x="{X0}" y="0" width="{n(full + 4)}" height="{H}"/></clipPath>'
        lines += f'<g class="ln ln{i}" clip-path="url(#c{i})">' + run(text, X0, 40.5, SZ, 'mono', PAL['text']) + '</g>'
        carets += (f'<g class="cr cr{i}" style="opacity:{1 if i == 0 else 0}"><rect class="blink" x="{X0 + 2}" y="19" width="3" height="26" rx="1" '
                   f'fill="{PAL["ember"]}"/></g>')
    cs = f'<clipPath id="cs"><path d="{chamfer(1, 1, W - 2, H - 2, 14)}"/></clipPath>'
    b = card(W, H, c=14, grid=False)
    b += (f'<g clip-path="url(#cs)"><rect x="0" y="0" width="150" height="{H}" fill="url(#hl)"/>'
          f'<rect class="sweep" x="-200" y="{H - 3}" width="200" height="2" fill="url(#acc)" opacity=".9"/></g>')
    b += (f'<path d="M30 22l11 10-11 10" fill="none" stroke="{PAL["ember"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<path d="M46 44h12" stroke="{PAL["ember"]}" stroke-width="2.6" stroke-linecap="round" opacity=".6"/>')
    b += lines + carets
    hl = f'<linearGradient id="hl" x1="0" x2="1"><stop stop-color="{PAL["teal"]}" stop-opacity=".16"/><stop offset="1" stop-color="{PAL["teal"]}" stop-opacity="0"/></linearGradient>'
    return document(W, H, 'Computer Science Engineering Student, aspiring data scientist, AI and machine learning enthusiast',
                    b, css, clips + cs + hl)


# --------------------------------------------------------------------------- terminal
KW, STR, CLS, FN, TXT, DIM = '#b8a6ff', PAL['amber'], PAL['teal'], PAL['azure'], PAL['text'], PAL['dim']
CODE = [
    [('$ ', CLS), ('cat developer.py', TXT)],
    [('class ', KW), ('TanushRaina', CLS), (':', TXT)],
    [('    name', TXT), (' = ', DIM), ('"Tanush Raina"', STR)],
    [('    education', TXT), (' = ', DIM), ('"B.Tech CSE (AI & ML)"', STR)],
    [('    institute', TXT), (' = ', DIM), ('"MIET Jammu"', STR)],
    [('    focus', TXT), (' = ', DIM), ('"Data Science, AI & ML"', STR)],
    [('    interests', TXT), (' = ', DIM), ('"Development, Security, Automation"', STR)],
    [('    goal', TXT), (' = ', DIM), ('"Data Scientist"', STR)],
    [],
    [('    def ', KW), ('mission', FN), ('(self):', TXT)],
    [('        return ', KW), ('"Learn. Build. Innovate."', STR)],
    [('$ ', CLS)],
]


def terminal():
    W, H, SZ, LH, X0, Y0 = 960, 420, 18, 28, 84, 98
    adv = width('M', SZ, 'mono')
    css = ('.tl{transform-box:fill-box;transform-origin:0 50%}.blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}'
           '@keyframes tp{from{transform:scaleX(0)}}')
    clips, rows, t = '', '', .5
    num = 0
    for i, segs in enumerate(CODE):
        y = Y0 + i * LH
        if not segs:
            num += 1
            rows += run(str(num), X0 - 22, y, 13, 'mono', DIM, 'end')
            continue
        text = ''.join(s for s, _ in segs)
        N = len(text)
        dur = max(.25, N * .02)
        css += f'.tl{i}{{animation:tp {dur:.2f}s steps({N},end) {t:.2f}s both}}'
        clips += f'<clipPath id="k{i}"><rect class="tl tl{i}" x="{X0}" y="{y - 22}" width="{n(N * adv + 6)}" height="30"/></clipPath>'
        x, g = X0, ''
        for s, col in segs:
            if s.strip() or s == '$ ':
                g += run(s, x, y, SZ, 'mono', col)
            x += len(s) * adv
        if not text.startswith('$'):
            num += 1
            rows += run(str(num), X0 - 22, y, 13, 'mono', DIM, 'end')
        rows += f'<g clip-path="url(#k{i})">{g}</g>'
        t += dur + .1
        if i == len(CODE) - 1:
            css += f'.cin{{animation:cin .01s linear {t:.2f}s both}}@keyframes cin{{from{{opacity:0}}}}'
            rows += (f'<g class="cin"><rect class="blink" x="{X0 + 2 * adv + 2}" y="{y - 16}" width="{n(adv)}" height="21" fill="{PAL["ember"]}"/></g>')
    b = card(W, H, c=22, grid=False)
    b += f'<path d="{chamfer(1, 1, W - 2, 48, 22, ("tr",))}" fill="#0b2231" fill-opacity=".9"/><path d="M1 49H{W - 1}" stroke="{PAL["line"]}"/>'
    for i, col in enumerate([PAL['ember'], PAL['amber'], PAL['teal']]):
        b += f'<circle cx="{30 + i * 22}" cy="25" r="6" fill="{col}" fill-opacity=".9"/>'
    b += run('tanush@neural-interface: ~', 116, 30, 14, 'mono', PAL['mute'], tracking=.4)
    b += f'<path d="M{X0 - 12} 66V{H - 22}" stroke="{PAL["line"]}" stroke-opacity=".8"/>'
    cx, cy = 790, 240
    c_art, c_css = art.core()
    css += c_css
    b += (f'<circle cx="{cx}" cy="{cy}" r="170" fill="url(#halo)"/><g transform="translate({cx} {cy}) scale(1.55)">{c_art}</g>'
          + brackets(662, 84, 256, 312, 20, PAL['teal'], 1.3, .45))
    b += rows
    return document(W, H, 'developer.py \u2014 Tanush Raina, B.Tech CSE (AI and ML), MIET Jammu', b, css, clips,
                    'Terminal window printing a Python class that describes Tanush Raina.')


# --------------------------------------------------------------------------- section chapters
# idx, title, tag, anchor, nav label, icon path (24 x 24 outline), accent
SECTIONS = [
    ('01', 'ABOUT ME', 'IDENTITY', 'about', 'ABOUT', 'M12 4.2a3.8 3.8 0 100 7.6 3.8 3.8 0 000-7.6zM4.5 20c0-4.2 3.3-6.8 7.5-6.8s7.5 2.6 7.5 6.8', PAL['teal']),
    ('02', 'SELECTED PROJECTS', 'BUILDS', 'projects', 'PROJECTS', 'M12 3l8 4.5v9L12 21l-8-4.5v-9zM4 7.5l8 4.5 8-4.5M12 12v9', PAL['azure']),
    ('03', 'TECHNICAL TOOLKIT', 'STACK', 'toolkit', 'TOOLKIT', 'M12 3l9 4.5-9 4.5-9-4.5zM3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5', PAL['violet']),
    ('04', 'GITHUB ACTIVITY', 'TELEMETRY', 'activity', 'ACTIVITY', 'M3 12.5h4l2.5-6.5 4 12 2.5-5.5H21', PAL['lime']),
    ('05', 'CERTIFICATIONS & ACHIEVEMENTS', 'CREDENTIALS', 'credentials', 'CREDENTIALS', 'M12 3l8 3v6c0 4.5-3.2 7.6-8 9-4.8-1.4-8-4.5-8-9V6zM8.4 12l2.6 2.6 4.6-5.2', PAL['amber']),
    ('06', 'LEARNING ROADMAP', 'TRAJECTORY', 'roadmap', 'ROADMAP', 'M6 18.5a2.2 2.2 0 100-4.4 2.2 2.2 0 000 4.4zM18 9.9a2.2 2.2 0 100-4.4 2.2 2.2 0 000 4.4zM6 14.1C6 8.5 18 15.5 18 9.9', PAL['ember']),
    ('07', 'CONNECT', 'CHANNELS', 'connect', 'CONNECT', 'M12 10.6a1.4 1.4 0 100 2.8 1.4 1.4 0 000-2.8zM8.2 8.2a5.4 5.4 0 000 7.6M15.8 8.2a5.4 5.4 0 010 7.6M5.2 5.2a9.6 9.6 0 000 13.6M18.8 5.2a9.6 9.6 0 010 13.6', PAL['teal']),
]


def section(idx, title, tag, icon, accent):
    W, H = 960, 76
    ix, iy = 46, 38
    tx = 92
    tsz, ttr = 19, 3.4
    tw = width(title, tsz, 'disp', ttr)
    tagw = width(tag, 12.5, 'ui', 3)
    x1, x2 = tx + tw + 30, W - 34 - tagw - 26
    d = chamfer(1, 1, W - 2, H - 2, 16, ('tl', 'br'))
    css = (PULSE_CSS + SPIN + '.hx{transform-box:fill-box;transform-origin:center;animation:spin 26s linear infinite}'
           '.ic{animation:ic 3.6s ease-in-out infinite}@keyframes ic{50%{stroke-opacity:.55}}')
    defs_ = (f'<clipPath id="cp"><path d="{d}"/></clipPath>'
             f'<radialGradient id="gl" gradientUnits="userSpaceOnUse" cx="{ix}" cy="{iy}" r="170"><stop stop-color="{accent}" stop-opacity=".30"/>'
             f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    b = f'<path d="{d}" fill="url(#bg)"/><g clip-path="url(#cp)"><path d="{d}" fill="url(#gl)"/><path d="{d}" fill="url(#scan)"/></g>'
    b += f'<path d="{d}" fill="none" stroke="{accent}" stroke-opacity=".32"/>'
    # medallion
    hexa = 'M0 -27L23.4 -13.5V13.5L0 27L-23.4 13.5V-13.5Z'
    b += (f'<g transform="translate({ix} {iy})"><path d="{hexa}" fill="#061722" stroke="{accent}" stroke-opacity=".9" stroke-width="1.6"/>'
          f'<g class="hx"><path d="M0 -33L28.6 -16.5V16.5L0 33L-28.6 16.5V-16.5Z" fill="none" stroke="{accent}" stroke-opacity=".45" stroke-dasharray="3 9"/></g>'
          f'<g transform="translate(-14 -14) scale(1.17)" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" class="ic"><path d="{icon}"/></g></g>')
    b += run(title, tx, 46.5, tsz, 'disp', PAL['text'], tracking=ttr)
    if x2 - x1 > 30:
        b += (f'<circle cx="{n(x1)}" cy="38" r="2.6" fill="{accent}"/>' + pulse_line(x1 + 8, 38, x2 - 8, 38, accent, 'pl', 0, .3, 1)
              + f'<path d="M{n(x2)} 32.5l5.5 5.5l-5.5 5.5l-5.5 -5.5Z" fill="none" stroke="{accent}" stroke-opacity=".8"/>')
    b += run(tag, W - 34, 43, 12.5, 'ui', PAL['mute'], 'end', tracking=3)
    b += f'<path d="M{W - 16} {H - 12}h-40" stroke="{accent}" stroke-opacity=".7" stroke-width="2" stroke-linecap="round"/>'
    return document(W, H, title.title(), b, css, defs_)


# --------------------------------------------------------------------------- nav chips
def nav(idx, label, i, accent=None):
    W, H = 112, 40
    d = chamfer(1, 1, W - 2, H - 2, 9, ('tl', 'br'))
    defs_ = (f'<linearGradient id="sg" x1="0" x2="1"><stop stop-color="{PAL["teal"]}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{PAL["ice"]}" stop-opacity=".30"/><stop offset="1" stop-color="{PAL["teal"]}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="nc"><path d="{d}"/></clipPath>')
    b = (f'<path d="{d}" fill="#061722"/><path d="{d}" fill="none" stroke="url(#edge)" stroke-opacity=".9"/>'
         f'<g clip-path="url(#nc)"><rect class="sw" x="-50" y="0" width="36" height="{H}" fill="url(#sg)"/></g>'
         f'<path d="M{W - 10} {H - 9}h-9" stroke="{PAL["teal"]}" stroke-width="1.6" stroke-linecap="round"/>'
         + run(label, W / 2, 25.2, 12, 'ui', PAL['soft'], 'middle', tracking=1.3))
    css = (f'.sw{{animation:sw 7s ease-in-out {i * .55:.2f}s infinite}}'
           f'@keyframes sw{{0%{{transform:skewX(-20deg) translateX(0)}}30%,100%{{transform:skewX(-20deg) translateX({W + 110}px)}}}}')
    return document(W, H, label.title(), b, css, defs_)


# --------------------------------------------------------------------------- connect buttons
def connect(label, accent, glyph, icons, W=262):
    H = 60
    d = chamfer(1.5, 1.5, W - 3, H - 3, 12, ('tr', 'bl'))
    if glyph == 'path':
        ico = f'<g transform="translate(22 15) scale(1.25)" fill="{accent}"><path d="{icons}" fill-rule="evenodd"/></g>'
    else:
        ico = run(glyph, 38, 38.5, 21, 'monob', accent, 'middle')
    b = (f'<path d="{d}" fill="url(#bg)"/><path d="{d}" fill="{accent}" fill-opacity=".07"/>'
         f'<path d="{d}" fill="none" stroke="{accent}" stroke-opacity=".38"/>'
         f'<path class="orbit" d="{d}" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" pathLength="100"/>'
         + ico + run(label, 68, 37.5, fit(label, 19, 'uib', W - 68 - 46, .4), 'uib', PAL['text'], tracking=.4) + arrow_ne(W - 24, 22, 8, accent))
    css = '.orbit{stroke-dasharray:14 86;animation:ob 4s linear infinite}@keyframes ob{to{stroke-dashoffset:-100}}'
    return document(W, H, label, b, css)


# --------------------------------------------------------------------------- footer
def footer():
    W, H, hz = 960, 270, 194
    clip = f'<clipPath id="cc"><path d="{chamfer(1, 1, W - 2, H - 2, 26, ("tr", "bl"))}"/></clipPath>'
    defs_ = (clip + f'<linearGradient id="hz" x1="0" x2="1"><stop stop-color="{PAL["ember"]}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="#ffe3c0"/><stop offset="1" stop-color="{PAL["ember"]}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="flr2" x1="0" x2="1"><stop stop-color="{PAL["ember"]}" stop-opacity="0"/>'
             f'<stop offset=".4" stop-color="{PAL["amber"]}" stop-opacity=".6"/><stop offset=".5" stop-color="#fff"/>'
             f'<stop offset=".6" stop-color="{PAL["amber"]}" stop-opacity=".6"/><stop offset="1" stop-color="{PAL["ember"]}" stop-opacity="0"/></linearGradient>')
    css = '.tw{animation:tw 5s ease-in-out infinite}@keyframes tw{50%{opacity:.35}}'
    s = f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    uri = data_uri('footer.webp', 'image/webp')
    if uri:
        s += f'<image href="{uri}" width="{W}" height="{H}" preserveAspectRatio="none"/>'
    for i, (cnt, dur, op) in enumerate(((16, 200, .6), (9, 110, .95))):
        s += f'<g class="fd fd{i}" opacity="{op}">{_stars(W, H, 90 + i, cnt, 142, hz - 8)}</g>'
        css += f'.fd{i}{{animation:drift {dur}s linear infinite}}'
    css += f'@keyframes drift{{to{{transform:translateX(-{W}px)}}}}'
    s += (f'<circle cx="480" cy="{hz}" r="150" fill="url(#halo3)" opacity=".8"/>'
          f'<path d="M0 {hz}H{W}" stroke="url(#hz)" stroke-width="1.4"/>'
          f'<path d="M120 {hz + 7}H840" stroke="url(#hz)" stroke-opacity=".35"/><path d="M260 {hz + 15}H700" stroke="url(#hz)" stroke-opacity=".2"/>'
          f'<ellipse class="fl" cx="480" cy="{hz}" rx="400" ry="1.7" fill="url(#flr2)"/>'
          f'<circle class="core" cx="480" cy="{hz}" r="22" fill="url(#halo3)"/><circle class="core" cx="480" cy="{hz}" r="3.6" fill="#fff"/>')
    css += ('.core{transform-box:fill-box;transform-origin:center;animation:core 4.6s ease-in-out infinite}@keyframes core{50%{transform:scale(1.4);opacity:.7}}'
            '.fl{transform-box:fill-box;transform-origin:center;animation:fl 8s ease-in-out infinite}@keyframes fl{0%,100%{transform:scaleX(.8);opacity:.7}50%{transform:scaleX(1);opacity:1}}')
    b = f'<g clip-path="url(#cc)">{s}</g>'
    l1, l2 = 'Turning curiosity into code,', 'and ideas into intelligent solutions.'
    sz = min(24, 860 / max(width(l1, 1, 'disp', .03), width(l2, 1, 'disp', .03)))
    b += run(l1, 480, 62, sz, 'disp', PAL['text'], 'middle', tracking=.7)
    b += run(l2, 480, 62 + sz * 1.7, sz, 'disp', 'url(#acc)', 'middle', tracking=.7)
    b += run('TANUSH RAINA  /  ALWAYS LEARNING', 480, 62 + sz * 1.7 + 34, 13, 'ui', PAL['lilac'], 'middle', tracking=3.4)
    b += (f'<g transform="translate(480 {H - 40})"><path class="up" d="M-7 4L0 -3L7 4" fill="none" stroke="{PAL["amber"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
          + run('BACK TO TOP', 480, H - 14, 11.5, 'ui', PAL['mute'], 'middle', tracking=3))
    css += '.up{animation:up 2.4s ease-in-out infinite}@keyframes up{0%,100%{transform:translateY(2px);opacity:.5}50%{transform:translateY(-3px);opacity:1}}'
    b += brackets(14, 14, W - 28, H - 28, 22, PAL['ember'], 1.4, .45)
    return document(W, H, 'Turning curiosity into code, and ideas into intelligent solutions.', b, css, defs_)


# --------------------------------------------------------------------------- roadmap
ROADMAP = [
    ('FOUNDATIONS', PAL['teal'], ['Python', 'C', 'DSA fundamentals']),
    ('CURRENT FOCUS', PAL['ember'], ['Data Science', 'Machine Learning', 'DSA practice']),
    ('NEXT HORIZON', PAL['violet'], ['Deep Learning', 'Generative AI', 'MLOps', 'Cloud Computing']),
]


def roadmap():
    W, H = 960, 316
    pw, gap, y0 = 286, 34, 74
    xs = [(W - (3 * pw + 2 * gap)) / 2 + i * (pw + gap) for i in range(3)]
    cxs = [x + pw / 2 for x in xs]
    py = 38
    css = PULSE_CSS + ('.halo{transform-box:fill-box;transform-origin:center;animation:ha 2.6s ease-out infinite}'
                       '@keyframes ha{0%{transform:scale(.7);opacity:.9}100%{transform:scale(3);opacity:0}}'
                       '.halo2{animation-delay:-1.3s}.cur{animation:cur 2.6s ease-in-out infinite}@keyframes cur{50%{stroke-opacity:.45}}'
                       '.dash{animation:dsh 2.4s linear infinite}@keyframes dsh{to{stroke-dashoffset:-20}}')
    b = card(W, H, c=24, grid=True)
    # flight path: solid + travelling light until the current waypoint, dashed beyond it
    b += (f'<path d="M{n(cxs[0])} {py}H{n(cxs[1])}" stroke="{PAL["teal"]}" stroke-opacity=".45" stroke-width="1.6"/>'
          + pulse_line(cxs[0] + 12, py, cxs[1] - 12, py, PAL['ice'], 'pl', 0, 0, 1.2)
          + f'<path class="dash" d="M{n(cxs[1] + 14)} {py}H{n(cxs[2] - 14)}" stroke="{PAL["violet"]}" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="4 6"/>')
    for i, (label, col, items) in enumerate(ROADMAP):
        x, cx_ = xs[i], cxs[i]
        d = chamfer(x, y0, pw, 220, 18, ('tr', 'bl'))
        cur = i == 1
        b += f'<path d="{d}" fill="url(#panel)"/>'
        if cur:
            b += f'<path d="{d}" fill="{PAL["ember"]}" fill-opacity=".05"/>'
        b += (f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{.85 if cur else .42}"'
              + (' class="cur"' if cur else (' stroke-dasharray="5 6"' if i == 2 else '')) + '/>')
        b += f'<path d="M{n(cx_)} {py + 12}V{y0}" stroke="{col}" stroke-opacity=".55"/>'
        if i == 0:
            b += (f'<circle cx="{n(cx_)}" cy="{py}" r="10" fill="{col}"/><path d="M{n(cx_ - 4.5)} {py}l3.2 3.4l5.8-6.4" stroke="#02161c" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        elif cur:
            b += (f'<circle class="halo" cx="{n(cx_)}" cy="{py}" r="10" fill="none" stroke="{col}" stroke-width="1.6"/>'
                  f'<circle class="halo halo2" cx="{n(cx_)}" cy="{py}" r="10" fill="none" stroke="{col}" stroke-width="1.6"/>'
                  f'<circle cx="{n(cx_)}" cy="{py}" r="10" fill="{col}"/><circle cx="{n(cx_)}" cy="{py}" r="3.4" fill="#2a0e00"/>')
        else:
            b += f'<circle cx="{n(cx_)}" cy="{py}" r="10" fill="#07131d" stroke="{col}" stroke-width="2" stroke-dasharray="3 3.4"/>'
        b += run(f'0{i + 1}', x + 24, y0 + 38, 13, 'mono', PAL['dim'], tracking=1)
        b += run(label, x + 54, y0 + 38, 15, 'disp', col, tracking=1.6)
        b += f'<path d="M{x + 24} {y0 + 54}H{x + pw - 24}" stroke="{col}" stroke-opacity=".25"/>'
        for j, item in enumerate(items):
            yy = y0 + 92 + j * 33
            b += (f'<path d="M{x + 30} {yy - 11.5}l5 5l-5 5l-5 -5Z" fill="{col}" fill-opacity=".9"/>'
                  + run(item, x + 48, yy, 20, 'ui', PAL['text'], tracking=.1))
    return document(W, H, 'Learning roadmap: foundations, current focus and next horizon', b, css)
