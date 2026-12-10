"""Project cards, technical-toolkit rack and certification cards."""
import art
from common import PAL, arrow_ne, fit, n, run, save, width, wrap_text
from hud import brackets, card, chamfer, chip, document

PROJECTS = [
    dict(key='scamlens', cat='CYBERSECURITY', title='ScamLens 3.0',
         desc='Privacy-first, explainable scam risk analysis.', chips=['TypeScript', 'Python', 'Local ML'],
         art='shield', color=PAL['teal'], link=True),
    dict(key='hydronex', cat='INTELLIGENT SYSTEMS', title='HydroNex AI',
         desc='Intelligent water management and monitoring.', chips=['Water management', 'Monitoring'],
         art='droplet', color=PAL['azure'], link=False),
    dict(key='weather', cat='APPLIED MACHINE LEARNING', title='AI Weather Risk Prediction',
         desc='Weather risk scoring and decision support.', chips=['FastAPI', 'React', 'scikit-learn', 'LangGraph'],
         art='storm', color=PAL['violet'], link=True),
    dict(key='studyai', cat='EDUCATIONAL TECHNOLOGY', title='StudyAI',
         desc='AI-powered educational assistant.', chips=['Education', 'AI assistance'],
         art='book', color=PAL['lime'], link=False),
    dict(key='rpa', cat='AUTOMATION', title='RPA Automation',
         desc='Intelligent workflow automation.', chips=['Process automation', 'Workflows'],
         art='gears', color=PAL['ember'], link=False),
]
DATA_WORK = [
    dict(key='ibm-stock', title='IBM Stock Data Analysis', sub='Stock data project \u00b7 IBM Data Science',
         art='chart', color=PAL['teal']),
    dict(key='spacex', title='SpaceX Falcon 9 Capstone', sub='Capstone work \u00b7 IBM Data Science',
         art='rocket', color=PAL['amber']),
]
BASE_CSS = ('.bar{animation:barp 3.2s ease-in-out infinite}@keyframes barp{50%{opacity:.4}}'
            '.pl{stroke-dasharray:12 188;stroke-dashoffset:12;animation:plm 3.6s linear infinite}'
            '@keyframes plm{0%{stroke-dashoffset:12}60%,100%{stroke-dashoffset:-100}}')


def _shine(W, H, c, i=0):
    """A faint light sweep that crosses the card now and then. Returns (defs, svg, css)."""
    d = chamfer(1, 1, W - 2, H - 2, c)
    defs = (f'<clipPath id="pc"><path d="{d}"/></clipPath>'
            f'<linearGradient id="shn" x1="0" x2="1"><stop stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{PAL["ice"]}" stop-opacity=".13"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    svg = f'<g clip-path="url(#pc)"><rect class="shn" x="-120" y="0" width="90" height="{H}" fill="url(#shn)"/></g>'
    css = (f'.shn{{animation:shn 11s ease-in-out {i * 1.7:.1f}s infinite}}'
           f'@keyframes shn{{0%,62%{{transform:translateX(0) skewX(-20deg)}}100%{{transform:translateX({W + 260}px) skewX(-20deg)}}}}')
    return defs, svg, css


def _halo(color, cx, cy, rx, ry):
    g = (f'<radialGradient id="ah"><stop stop-color="{color}" stop-opacity=".32"/>'
         f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    return g, f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#ah)"/>'


def _status(p, x_right, y, size=11.5):
    label = 'PUBLIC SOURCE' if p['link'] else 'ACADEMIC PROJECT'
    tw = width(label, size, 'ui', 1.6)
    extra = 18 if p['link'] else 0
    w = tw + 26 + extra
    col = p['color'] if p['link'] else PAL['mute']
    x = x_right - w
    s = (f'<rect x="{n(x)}" y="{y}" width="{n(w)}" height="{size + 12}" rx="{(size + 12) / 2}" fill="{col}" fill-opacity=".1" '
         f'stroke="{col}" stroke-opacity=".5"/>' + run(label, x + 13, y + size + 4, size, 'ui', col, tracking=1.6))
    if p['link']:
        s += arrow_ne(x + w - 12, y + 7, 6, col)
    return s


def project_feature(p, i=0):
    W, H = 960, 222
    c = p['color']
    g, halo = _halo(c, 826, 118, 260, 160)
    sd, sv, sc = _shine(W, H, 22, i)
    body_art, css_art = art.ILLUSTRATIONS[p['art']]()
    b = card(W, H, c=22) + halo + sv
    b += (f'<rect class="bar" x="24" y="34" width="4" height="{H - 68}" rx="2" fill="{c}"/>'
          f'<path class="pl" d="M26 {H - 34}V34" stroke="{PAL["ice"]}" stroke-width="3" fill="none" pathLength="100"/>')
    b += run(p['cat'], 56, 56, 13, 'ui', c, tracking=3)
    ts = fit(p['title'], 38, 'disp', 600, 1)
    b += run(p['title'], 54, 108, ts, 'disp', PAL['text'], tracking=1)
    b += run(p['desc'], 56, 148, 24, 'ui', PAL['soft'])
    x = 56
    for label in p['chips']:
        s, w = chip(x, 168, label, c, 13, 'ui', 13, 30)
        b += s; x += w + 10
    b += brackets(736, 42, 190, 150, 18, c, 1.4, .55)
    b += f'<g transform="translate(831 118) scale(1.5)">{body_art}</g>'
    b += _status(p, 936, 18)
    return document(W, H, f'{p["title"]} \u2014 {p["desc"]}', b, BASE_CSS + css_art + sc, g + sd)


def project_tile(p, i=0):
    W, H = 472, 250
    c = p['color']
    g, halo = _halo(c, 388, 134, 140, 140)
    sd, sv, sc = _shine(W, H, 18, i)
    body_art, css_art = art.ILLUSTRATIONS[p['art']]()
    b = card(W, H, c=18) + halo + sv
    b += f'<rect class="bar" x="16" y="30" width="3" height="{H - 60}" rx="1.5" fill="{c}"/>'
    b += run(p['cat'], 36, 52, 11.5, 'ui', c, tracking=2.4)
    tsize = 26
    y = 90
    for ln in wrap_text(p['title'], tsize, 'uib', 270, .1):
        b += run(ln, 35, y, tsize, 'uib', PAL['text'], tracking=.1); y += 31
    y += 2
    for ln in wrap_text(p['desc'], 17, 'ui', 290):
        b += run(ln, 36, y, 17, 'ui', PAL['soft']); y += 23
    x = 36
    for label in p['chips']:
        s, w = chip(x, H - 50, label, c, 12, 'ui', 11, 27, tracking=.2)
        b += s; x += w + 7
    b += brackets(332, 74, 118, 118, 13, c, 1.3, .5)
    b += f'<g transform="translate(391 133) scale(.9)">{body_art}</g>'
    b += _status(p, W - 14, 14, 10.5)
    return document(W, H, f'{p["title"]} \u2014 {p["desc"]}', b, BASE_CSS + css_art + sc, g + sd)


def data_tile(d, i=0):
    W, H = 472, 104
    c = d['color']
    g, halo = _halo(c, 410, 52, 120, 76)
    sd, sv, sc = _shine(W, H, 16, i)
    body_art, css_art = art.ILLUSTRATIONS[d['art']]()
    b = card(W, H, c=16) + halo + sv
    b += f'<rect class="bar" x="16" y="24" width="3" height="{H - 48}" rx="1.5" fill="{c}"/>'
    b += run('DATA SCIENCE WORK', 36, 34, 11, 'ui', c, tracking=2.4)
    b += run(d['title'], 35, 63, fit(d['title'], 23, 'uib', 320), 'uib', PAL['text'], tracking=.1)
    b += run(d['sub'], 36, 87, 15, 'ui', PAL['soft'])
    b += f'<g transform="translate(392 58) scale(.78)">{body_art}</g>'
    b += arrow_ne(W - 20, 24, 8, c)
    return document(W, H, f'{d["title"]} \u2014 {d["sub"]}', b, BASE_CSS + css_art + sc, g + sd)


# --------------------------------------------------------------------------- toolkit rack
STACK = [
    ('PROGRAMMING', PAL['teal'], [('C', 'c'), ('Python', 'python'), ('JavaScript', 'javascript'), ('TypeScript', 'typescript')]),
    ('AI / ML', PAL['violet'], [('scikit-learn', 'scikit-learn'), ('LangGraph', 'langgraph'), ('OpenCV', 'opencv')]),
    ('DATA SCIENCE', PAL['azure'], [('NumPy', 'numpy'), ('pandas', 'pandas'), ('Jupyter', 'jupyter')]),
    ('FRONTEND', PAL['rose'], [('HTML', 'html'), ('CSS', 'css'), ('React', 'react'), ('Tailwind CSS', 'tailwind')]),
    ('BACKEND', PAL['lime'], [('FastAPI', 'fastapi'), ('Flask', 'flask')]),
    ('DATABASES', '#7dd3fc', [('SQLite', 'sqlite'), ('PostgreSQL', 'postgresql')]),
    ('DEVELOPER TOOLS', '#8ea2ff', [('Git', 'git'), ('GitHub', 'github'), ('VS Code', 'vscode'), ('Docker', 'docker'), ('Node.js', 'nodejs')]),
    ('AUTOMATION', PAL['amber'], [('GitHub Actions', 'github-actions'), ('UiPath', 'uipath')]),
]


def stack(icons):
    M, RH, GAP, LABEL_W = 18, 58, 8, 218
    W = 960
    H = M * 2 + RH * len(STACK) + GAP * (len(STACK) - 1)
    b = card(W, H, c=22)
    css = ('.pw{animation:pw 9s ease-in-out infinite}@keyframes pw{0%,100%{opacity:.8}7%{opacity:1}16%{opacity:.8}}'
           '.pl{stroke-dasharray:8 192;stroke-dashoffset:8;animation:plm 5s linear infinite}'
           '@keyframes plm{0%{stroke-dashoffset:8}55%,100%{stroke-dashoffset:-100}}')
    clips = ''
    for i, (cat, col, items) in enumerate(STACK):
        y = M + i * (RH + GAP)
        d = chamfer(M, y, W - M * 2, RH, 12, ('tr', 'bl'))
        clips += f'<clipPath id="r{i}"><path d="{d}"/></clipPath>'
        b += (f'<path d="{d}" fill="url(#panel)"/><path d="{d}" fill="{col}" fill-opacity=".035"/>'
              f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity=".28"/>'
              f'<rect x="{M}" y="{y + 12}" width="3" height="{RH - 24}" rx="1.5" fill="{col}"/>')
        b += run(cat, M + 24, y + RH / 2 + 5.5, 15, 'uib', col, tracking=2)
        b += f'<path d="M{M + LABEL_W} {y + 14}V{y + RH - 14}" stroke="{col}" stroke-opacity=".3"/>'
        # signal running from the label to the icons
        b += (f'<path d="M{M + LABEL_W} {y + RH / 2}H{W - M - 14}" stroke="{col}" stroke-opacity=".12"/>'
              f'<path class="pl" style="animation-delay:{-i * .6:.1f}s" d="M{M + LABEL_W} {y + RH / 2}H{W - M - 14}" stroke="{col}" stroke-width="2" pathLength="100" fill="none"/>')
        x = M + LABEL_W + 20
        for j, (name, key) in enumerate(items):
            tw = width(name, 16, 'ui', .1)
            w = 22 + 12 + tw + 30
            b += f'<path d="{chamfer(x, y + 9, w, RH - 18, 8, ("tr", "bl"))}" fill="#06131d" stroke="{col}" stroke-opacity=".34"/>'
            b += (f'<g class="pw" style="animation-delay:{-(i * .5 + j * .32):.2f}s" transform="translate({n(x + 15)} {y + RH / 2 - 11}) scale(.92)" '
                  f'fill="{col}"><path d="{icons[key]}" fill-rule="evenodd"/></g>')
            b += run(name, x + 15 + 22 + 12, y + RH / 2 + 5.6, 16, 'ui', PAL['text'], tracking=.1)
            x += w + 10
    return document(W, H, 'Technical toolkit', b, css, clips)


# --------------------------------------------------------------------------- certification cards
def _medal(c):
    star = 'M0 -9L2.6 -3L9 -2.4L4.2 1.8L5.6 8L0 4.8L-5.6 8L-4.2 1.8L-9 -2.4L-2.6 -3Z'
    return (f'<path d="M-12 18L-18 46L-8 40L-2 48L2 20ZM12 18L18 46L8 40L2 48L-2 20Z" fill="{c}" fill-opacity=".25" stroke="{c}" '
            f'stroke-linejoin="round"/><circle r="24" fill="#06131d" stroke="{c}" stroke-width="2.4" filter="url(#glow)"/>'
            f'<g class="ct-spin"><circle r="18" fill="none" stroke="{c}" stroke-opacity=".6" stroke-dasharray="2 4"/></g>'
            f'<path d="{star}" fill="{c}" transform="scale(1.35)"/>')


def _badge(c):
    hexa = 'M0 -27L23.4 -13.5V13.5L0 27L-23.4 13.5V-13.5Z'
    return (f'<path d="{hexa}" fill="#06131d" stroke="{c}" stroke-width="2.4" stroke-linejoin="round" filter="url(#glow)"/>'
            f'<g class="ct-spin"><path d="M0 -19L16.4 -9.5V9.5L0 19L-16.4 9.5V-9.5Z" fill="none" stroke="{c}" stroke-opacity=".6" stroke-dasharray="2 4"/></g>'
            f'<path d="M-9 1L-3 7L9 -7" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


CERTS = [
    dict(key='ibm', label='IBM / CERTIFICATE', title=['IBM Data Science', 'Professional Certificate'],
         chips=['COMPLETED', 'SELF-REPORTED'], color=PAL['azure'], art=_medal),
    dict(key='yesist', label='IEEE / COMPETITION', title=['IEEE YESIST12', 'HydroNex AI'],
         chips=['PARTICIPATION', 'TEAM COMPETITION', 'SELF-REPORTED'], color=PAL['amber'], art=_badge),
]


def cert(cd, i=0):
    W, H = 472, 160
    c = cd['color']
    g, halo = _halo(c, 72, 80, 120, 100)
    sd, sv, sc = _shine(W, H, 18, i)
    b = card(W, H, c=18) + halo + sv
    b += f'<g transform="translate(72 68)">{cd["art"](c)}</g>'
    b += f'<path d="M130 30V{H - 30}" stroke="{c}" stroke-opacity=".3"/>'
    b += run(cd['label'], 150, 42, 11.5, 'ui', c, tracking=2.4)
    y = 74
    for ln in cd['title']:
        b += run(ln, 149, y, fit(ln, 21, 'uib', 300), 'uib', PAL['text'], tracking=.1); y += 28
    x = 150
    for label in cd['chips']:
        s, w = chip(x, H - 48, label, c if label != 'SELF-REPORTED' else PAL['mute'], 10, 'ui', 7, 24, tracking=.2)
        b += s; x += w + 5
    assert x - 5 <= W - 14, f'credential chips overflow the card ({x - 5} > {W - 14})'
    css = '@keyframes spin{to{transform:rotate(360deg)}}.ct-spin{animation:spin 14s linear infinite}' + sc
    return document(W, H, ' '.join(cd['title']) + ' (' + ', '.join(c_.lower() for c_ in cd['chips']) + ')', b, css, g + sd)


def build(icons):
    save('project-cards/scamlens.svg', project_feature(PROJECTS[0], 0))
    for k, p in enumerate(PROJECTS[1:], 1):
        save(f'project-cards/{p["key"]}.svg', project_tile(p, k))
    for k, d in enumerate(DATA_WORK):
        save(f'project-cards/{d["key"]}.svg', data_tile(d, k))
    save('stack.svg', stack(icons))
    for k, cd in enumerate(CERTS):
        save(f'certs/{cd["key"]}.svg', cert(cd, k))
