"""Generate GitHub-visible activity SVGs from real API data, using only the standard library.

Run by .github/workflows (see publish.sh). Visuals use the shared design system in hud.py.
    python3 scripts/generate_activity.py               dashboard, languages, city
    python3 scripts/generate_activity.py snake-static  flat contribution grid (reduced-motion fallback)
    python3 scripts/generate_activity.py snake-frame   put the generated snake inside the HUD frame
"""
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from collections import Counter
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import quote
import json, os, re, sys, math, time
from xml.etree import ElementTree as ET

from hud import PAL, LEVELS, LANG_COLORS, run, width, card, chamfer, brackets, document, seeded, n, cap_height

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'animations'


# --------------------------------------------------------------------------- GitHub API
def api(url, token, payload=None):
    h = {'Accept': 'application/vnd.github+json', 'User-Agent': 'Neural-Interface-Profile',
         'Authorization': f'Bearer {token}', 'X-GitHub-Api-Version': '2022-11-28'}
    if payload is not None: h['Content-Type'] = 'application/json'
    body = None if payload is None else json.dumps(payload).encode()
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=h, data=body), timeout=40) as r: return json.load(r)
        except (HTTPError, URLError, TimeoutError) as e:
            retryable = not isinstance(e, HTTPError) or e.code in (429, 500, 502, 503, 504)
            if attempt == 3 or not retryable: raise
            time.sleep(2 ** (attempt + 1))

def gql(token, query, variables):
    r = api('https://api.github.com/graphql', token, {'query': query, 'variables': variables})
    if r.get('errors'): raise RuntimeError('GitHub GraphQL request failed: ' + str(r['errors']))
    return r['data']

def fetch_calendar(user, token):
    q = '''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}'''
    u = gql(token, q, {'login': user})['user']
    if not u: raise ValueError('GitHub user not found')
    return u['contributionsCollection']['contributionCalendar']

def fetch_repos(user, token):
    repos = []; page = 1
    while True:
        part = api(f'https://api.github.com/users/{quote(user, safe="")}/repos?type=owner&per_page=100&page={page}', token)
        if not isinstance(part, list): raise ValueError('Invalid repositories response')
        repos.extend(r for r in part if not r.get('private'))
        if len(part) < 100: break
        page += 1
    counts = Counter()
    for r in repos:
        if not r['fork']:
            try:
                counts.update(api(f'https://api.github.com/repos/{quote(user, safe="")}/{quote(r["name"], safe="")}/languages', token))
            except (HTTPError, URLError, TimeoutError) as e:      # one unreadable repository must not blank the whole chart
                print(f'warning: skipped languages of {r["name"]}: {e}', file=sys.stderr)
    return repos, counts


# --------------------------------------------------------------------------- data helpers
def days(cal):
    return sorted([(date.fromisoformat(d['date']), int(d['contributionCount']), wi, di)
                   for wi, w in enumerate(cal['weeks']) for di, d in enumerate(w['contributionDays'])], key=lambda d: d[0])

def streaks(ds, today=None):
    today = today or datetime.now(timezone.utc).date(); counts = {d: n_ for d, n_, *_ in ds}; longest = run_ = 0; prev = None
    for d, n_, *_ in ds:
        run_ = run_ + 1 if n_ and prev and (d - prev).days == 1 else int(n_ > 0)
        longest = max(longest, run_); prev = d
    end = today if counts.get(today, 0) > 0 else today - timedelta(days=1); current = 0
    while counts.get(end, 0) > 0: current += 1; end -= timedelta(days=1)
    return current, longest

def level(n_, m): return 0 if not n_ else min(4, max(1, math.ceil(4 * n_ / max(1, m))))

def plural(v, unit): return f'{v} {unit}' if v == 1 else f'{v} {unit}s'


# --------------------------------------------------------------------------- shared pieces
COMMON_CSS = ('.blip{animation:blip 2.2s ease-in-out infinite}@keyframes blip{50%{opacity:.2}}'
              '.in{animation:in .8s cubic-bezier(.2,.8,.2,1) both}@keyframes in{from{opacity:0;transform:translateY(10px)}}'
              '.draw{stroke-dasharray:100;animation:draw 2s ease-out .4s both}@keyframes draw{from{stroke-dashoffset:100}}'
              '.sweep{animation:sw 7s linear infinite}@keyframes sw{to{transform:translateX(1160px) skewX(-20deg)}}'
              '.tk{animation:tk .4s ease-out both}@keyframes tk{from{opacity:0}}')
SPARK = (f'<linearGradient id="spk" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{PAL["teal"]}" stop-opacity=".5"/>'
         f'<stop offset="1" stop-color="{PAL["teal"]}" stop-opacity="0"/></linearGradient>')


def head(W, title, sub, tag='GITHUB API'):
    tw = width(tag, 11.5, 'ui', 1.8) + 38; x = W - 30 - tw
    b = run(title, 30, 44, 18, 'disp', PAL['text'], tracking=2.8) + run(sub, 31, 70, 15, 'ui', PAL['mute'])
    b += (f'<rect x="{n(x)}" y="25" width="{n(tw)}" height="26" rx="13" fill="{PAL["teal"]}" fill-opacity=".07" stroke="{PAL["teal"]}" stroke-opacity=".4"/>'
          f'<circle class="blip" cx="{n(x + 16)}" cy="38" r="3.4" fill="{PAL["teal"]}"/>'
          + run(tag, x + 28, 42.2, 11.5, 'ui', PAL['soft'], tracking=1.8))
    return b + f'<path d="M30 86H{W - 30}" stroke="url(#lg)" stroke-width="1.4"/>'


def sparkline(vals, x, y, w, h):
    vals = list(vals) or [0]; m = max(vals) or 1; k = max(1, len(vals) - 1)
    pts = [(x + w * i / k, y + h - h * v / m) for i, v in enumerate(vals)]
    line = 'M' + 'L'.join(f'{n(a)} {n(b)}' for a, b in pts)
    return (f'<path d="{line}L{n(x + w)} {n(y + h)}L{n(x)} {n(y + h)}Z" fill="url(#spk)"/>'
            f'<path class="draw" d="{line}" fill="none" stroke="url(#acc)" stroke-width="2" stroke-linejoin="round" '
            f'stroke-linecap="round" pathLength="100"/>')


def ticks(x, y, w, h, total, lit, color):
    gap = 3; tw = (w - gap * (total - 1)) / total; s = ''
    for i in range(total):
        on = i < lit
        anim = f'class="tk" style="animation-delay:{.5 + i * .05:.2f}s" ' if on else ''
        s += (f'<rect {anim}x="{n(x + i * (tw + gap))}" y="{y}" width="{n(tw)}" height="{h}" rx="1.5" '
              f'fill="{color if on else "#10283a"}"/>')
    return s


GLYPH = {  # 24x24 outline icons, drawn with a stroke
    'repo': 'M6 3h11a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM5 17h14M9 7h6',
    'star': 'M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z',
    'fork': 'M7 4a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM17 4a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM12 16a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM7 8v1a3 3 0 0 0 3 3h4a3 3 0 0 0 3-3V8M12 12v4',
}


def slab(x, y, w, h, col, c=14):
    """Instrument panel: glass body, tinted wash, rim and a bright corner tick."""
    d = chamfer(x, y, w, h, c)
    return (f'<path d="{d}" fill="url(#panel)"/><path d="{d}" fill="{col}" fill-opacity=".05"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity=".42"/>'
            f'<path d="M{x + 16} {y + 1}H{x + 64}" stroke="{col}" stroke-width="2.4"/>')


SWEEP_DEFS = (f'<linearGradient id="sg" x1="0" x2="1"><stop stop-color="{PAL["teal"]}" stop-opacity="0"/>'
              f'<stop offset=".5" stop-color="{PAL["ice"]}" stop-opacity=".12"/><stop offset="1" stop-color="{PAL["teal"]}" stop-opacity="0"/></linearGradient>')


# --------------------------------------------------------------------------- dashboard
def dashboard(cal, repos, stamp):
    W, H = 960, 374
    ds = days(cal); cur, long_ = streaks(ds)
    weekly = [sum(int(d['contributionCount']) for d in w['contributionDays']) for w in cal['weeks']]
    total = cal['totalContributions']
    b = card(W, H, c=22) + head(W, 'GITHUB TELEMETRY', 'Last-year contribution calendar \u2022 current public repository totals')
    b += f'<g clip-path="url(#cc)"><rect class="sweep" x="-160" y="0" width="90" height="{H}" fill="url(#sg)" transform="skewX(-20)"/></g>'
    clip = f'<clipPath id="cc"><path d="{chamfer(1, 1, W - 2, H - 2, 22)}"/></clipPath>'
    TW, G = 292, 14
    big = [('VISIBLE CONTRIBUTIONS', f'{total:,}', '', PAL['teal']),
           ('CURRENT STREAK', str(cur), 'day' if cur == 1 else 'days', PAL['azure']),
           ('LONGEST STREAK', str(long_), 'day' if long_ == 1 else 'days', PAL['violet'])]
    for i, (label, val, unit, col) in enumerate(big):
        x, y = 30 + i * (TW + G), 106
        b += f'<g class="in" style="animation-delay:{i * .12:.2f}s">' + slab(x, y, TW, 128, col)
        b += run(label, x + 18, y + 31, 12, 'ui', PAL['mute'], tracking=2) + run(val, x + 17, y + 76, 36, 'disp', 'url(#accv)')
        if unit: b += run(unit, x + 17 + width(val, 36, 'disp') + 12, y + 76, 19, 'ui', PAL['mute'])
        if i == 0:
            b += sparkline(weekly, x + 18, y + 88, TW - 36, 26)
        elif i == 1:
            b += ticks(x + 18, y + 98, TW - 36, 8, 20, round(20 * min(1, cur / max(long_, 1))) if cur else 0, col)
            b += run('vs longest streak', x + 18, y + 120, 11.5, 'ui', PAL['dim'], tracking=.6)
        else:
            b += ticks(x + 18, y + 98, TW - 36, 8, 30, min(long_, 30), col)
            b += run('scale: 30 days', x + 18, y + 120, 11.5, 'ui', PAL['dim'], tracking=.6)
        b += '</g>'
    small = [('PUBLIC REPOSITORIES', len(repos), 'repo', PAL['lime']),
             ('REPOSITORY STARS', sum(r['stargazers_count'] for r in repos), 'star', PAL['amber']),
             ('REPOSITORY FORKS', sum(r['forks_count'] for r in repos), 'fork', PAL['ember'])]
    for i, (label, val, icon, col) in enumerate(small):
        x, y = 30 + i * (TW + G), 248
        b += (f'<g class="in" style="animation-delay:{.4 + i * .12:.2f}s">' + slab(x, y, TW, 84, col)
              + f'<g transform="translate({x + 22} {y + 27}) scale(1.6)" fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round" '
              f'stroke-linejoin="round"><path d="{GLYPH[icon]}"/></g>'
              + run(label, x + 76, y + 33, 12, 'ui', PAL['mute'], tracking=2)
              + run(f'{val:,}', x + 75, y + 68, 28, 'disp', 'url(#accv)') + '</g>')
    b += run('UTC SNAPSHOT  ' + stamp, 31, 358, 12, 'ui', PAL['mute'], tracking=1.8)
    rd = width('REFRESHED DAILY', 12, 'ui', 1.8)
    b += f'<circle class="blip" cx="{n(W - 30 - rd - 14)}" cy="353.5" r="3.4" fill="{PAL["teal"]}"/>' + run('REFRESHED DAILY', W - 30, 358, 12, 'ui', PAL['mute'], 'end', tracking=1.8)
    b += brackets(12, 12, W - 24, H - 24, 18, PAL['teal'], 1.4, .4)
    return document(W, H, 'GitHub statistics', b, COMMON_CSS, clip + SWEEP_DEFS + SPARK,
                    f'{total} visible contributions, current streak {plural(cur, "day")}, longest streak {plural(long_, "day")}.')


# --------------------------------------------------------------------------- languages: radial instrument
def language_svg(langs):
    total = sum(langs.values()); entries = langs.most_common(7)
    W, H = 960, 398
    b = card(W, H, c=22) + head(W, 'LANGUAGE SIGNAL', 'Code bytes in owned, public, non-fork repositories')
    css = (COMMON_CSS + '@keyframes spin{to{transform:rotate(360deg)}}.rot{animation:spin 60s linear infinite}'
           '.dd{animation:dd 1.5s cubic-bezier(.3,.7,.2,1) both}@keyframes dd{from{stroke-dasharray:0 360}}'
           '.bar{transform-box:fill-box;transform-origin:0 50%;animation:bar 1.1s cubic-bezier(.2,.8,.2,1) both}@keyframes bar{from{transform:scaleX(0)}}')
    if not total:
        b += run('No language bytes reported by GitHub.', 30, 150, 20, 'ui', PAL['soft'])
        return document(W, H, 'Most-used languages', b, css)
    cx, cy, r0, step = 214, 246, 118, 14.5
    b += (f'<circle cx="{cx}" cy="{cy}" r="{r0 + 30}" fill="url(#halo)"/>'
          f'<g class="rot" style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="{r0 + 22}" fill="none" stroke="{PAL["dim"]}" stroke-dasharray="2 9"/></g>')
    arcs = ''
    for i, (name, v) in enumerate(entries):
        r = r0 - i * step; col = LANG_COLORS[i % len(LANG_COLORS)]; deg = 270 * v / total
        arcs += (f'<circle cx="{cx}" cy="{cy}" r="{n(r)}" fill="none" stroke="{PAL["line"]}" stroke-width="9" pathLength="360" stroke-dasharray="270 360"/>'
                 f'<circle class="dd" style="animation-delay:{i * .12:.2f}s" cx="{cx}" cy="{cy}" r="{n(r)}" fill="none" stroke="{col}" stroke-width="9" '
                 f'stroke-linecap="round" pathLength="360" stroke-dasharray="{max(deg, .6):.2f} 360"/>')
    b += f'<g transform="rotate(-90 {cx} {cy})">{arcs}</g>'
    b += run('CODE', cx, cy - 2 + 6, 14, 'disp', PAL['text'], 'middle', 2) + run('BYTES', cx, cy + 22, 11.5, 'ui', PAL['mute'], 'middle', 2.6)
    for i, (name, v) in enumerate(entries):
        y = 112 + i * 38; col = LANG_COLORS[i % len(LANG_COLORS)]; pct = v / total
        b += (f'<g class="in" style="animation-delay:{.15 + i * .08:.2f}s"><circle cx="440" cy="{y + 9}" r="5" fill="{col}"/>'
              + run(name, 460, y + 15.5, 20, 'ui', PAL['text'])
              + f'<rect x="676" y="{y + 3}" width="190" height="12" rx="3" fill="#0d2230"/>'
              f'<rect class="bar" style="animation-delay:{.3 + i * .1:.2f}s" x="676" y="{y + 3}" width="{max(190 * pct, 3):.1f}" height="12" rx="3" fill="{col}"/>'
              + run(f'{pct:.1%}', W - 30, y + 16, 18, 'uib', PAL['soft'], 'end') + '</g>')
    other = total - sum(v for _, v in entries)
    if other: b += run(f'Other languages: {other / total:.1%}', 440, 112 + len(entries) * 38 + 18, 14, 'ui', PAL['mute'])
    return document(W, H, 'Most-used languages', b, css, '', 'Share of code bytes per language: ' + ', '.join(f'{k} {v / total:.1%}' for k, v in entries))


# --------------------------------------------------------------------------- calendar (the reduced-motion snake fallback)
def calendar_svg(cal, title='CONTRIBUTION ACTIVITY'):
    W = 960; ds = days(cal); maxn = max((n_ for _, n_, *_ in ds), default=0); weeks = len(cal['weeks'])
    pitch = min(16, math.floor(860 / max(1, weeks))); cell = pitch - 3; gx, gy = 66, 118
    H = gy + 7 * pitch + 66
    b = card(W, H, c=22) + head(W, title, 'GitHub-visible activity \u2022 one cell per day')
    marks = []; prev = None
    for wi, w in enumerate(cal['weeks']):
        d0 = date.fromisoformat(w['contributionDays'][0]['date'])
        if d0.month != prev: marks.append((wi, d0)); prev = d0.month
    if len(marks) > 1 and marks[1][0] < 3: marks = marks[1:]
    for wi, d0 in marks: b += run(d0.strftime('%b').upper(), gx + wi * pitch, gy - 12, 11.5, 'ui', PAL['mute'], tracking=1.2)
    for row, lab in ((1, 'MON'), (3, 'WED'), (5, 'FRI')): b += run(lab, gx - 10, gy + row * pitch + cell - 2, 10.5, 'ui', PAL['dim'], 'end', tracking=1)
    plain, lit = '', ''
    rnd = seeded(5)
    for d, n_, w, row in ds:
        lv = level(n_, maxn); x, y = gx + w * pitch, gy + row * pitch
        extra = f' class="tw" style="animation-delay:{-rnd() * 5:.1f}s"' if n_ else ''
        edge = '' if n_ else ' stroke="#12303f" stroke-opacity=".8"'
        rect = (f'<rect{extra} x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[lv]}"{edge}>'
                f'<title>{d}: {n_} contributions</title></rect>')
        if lv >= 3: lit += rect
        else: plain += rect
    gw = weeks * pitch
    b += f'<g>{plain}</g><g>{lit}</g><g clip-path="url(#gc)"><rect class="beam" x="{gx - 60}" y="{gy - 4}" width="70" height="{7 * pitch + 6}" fill="url(#sg2)"/></g>'
    clip = f'<clipPath id="gc"><rect x="{gx}" y="{gy - 4}" width="{gw}" height="{7 * pitch + 6}"/></clipPath>'
    sweep = (f'<linearGradient id="sg2" x1="0" x2="1"><stop stop-color="{PAL["ice"]}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{PAL["ice"]}" stop-opacity=".22"/><stop offset="1" stop-color="{PAL["ice"]}" stop-opacity="0"/></linearGradient>')
    css = COMMON_CSS + f'.tw{{animation:tw 5s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.6}}}}.beam{{animation:bm 8s ease-in-out infinite}}@keyframes bm{{to{{transform:translateX({gw + 150}px)}}}}'
    ly = H - 24
    b += run(f'{cal["totalContributions"]:,} visible contributions in the calendar', 31, ly + 4, 15, 'ui', PAL['soft'])
    lx = W - 30 - 5 * 18 - width('MORE', 10.5, 'ui', 1.2) - 8
    b += run('LESS', lx - 10 - 5 * 18 - 4 - width('LESS', 10.5, 'ui', 1.2), ly + 4, 10.5, 'ui', PAL['dim'], tracking=1.2)
    for i, c in enumerate(LEVELS): b += f'<rect x="{lx - 5 * 18 - 4 + i * 18}" y="{ly - 7}" width="13" height="13" rx="3" fill="{c}"/>'
    b += run('MORE', lx + 4, ly + 4, 10.5, 'ui', PAL['dim'], tracking=1.2)
    return document(W, H, title, b, css, clip + sweep)


# --------------------------------------------------------------------------- isometric city
def shade(hex_, f):
    r, g, b_ = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(min(255, int(c * f)) for c in (r, g, b_))


def city_svg(cal):
    W, H = 960, 470
    ds = days(cal); maxn = max((n_ for _, n_, *_ in ds), default=0)
    U, V = (15.0, 3.3), (-8.4, 7.2); ox, oy = 112, 214; g = .12; hmax = 118
    P = lambda w, r: (ox + w * U[0] + r * V[0], oy + w * U[1] + r * V[1])
    weeks = len(cal['weeks'])
    b = card(W, H, c=22) + head(W, 'CONTRIBUTION CITY', 'Isometric calendar \u2022 height scales with daily activity')
    rnd = seeded(9)
    b += ''.join(f'<circle class="tw" style="animation-delay:{-rnd() * 5:.1f}s" cx="{n(30 + rnd() * 900)}" cy="{n(100 + rnd() * 120)}" r="{n(.6 + rnd() * 1.0)}" fill="{PAL["ice"]}"/>' for _ in range(40))
    b += f'<ellipse cx="480" cy="{H - 70}" rx="460" ry="120" fill="url(#halo3)" opacity=".55"/>'
    c0, c1, c2, c3 = P(-.3, -.3), P(weeks + .1, -.3), P(weeks + .1, 7.1), P(-.3, 7.1)
    quad = f'M{n(c0[0])} {n(c0[1])}L{n(c1[0])} {n(c1[1])}L{n(c2[0])} {n(c2[1])}L{n(c3[0])} {n(c3[1])}Z'
    b += f'<path d="{quad}" fill="#06131d" fill-opacity=".92" stroke="{PAL["azure"]}" stroke-opacity=".4"/>'
    for r in range(1, 7):
        a, z = P(-.3, r - .5), P(weeks + .1, r - .5)
        d = f'M{n(a[0])} {n(a[1])}L{n(z[0])} {n(z[1])}'
        b += f'<path d="{d}" stroke="{PAL["line"]}" stroke-opacity=".8" stroke-dasharray="2 6"/>'
        if r in (2, 4, 6):   # traffic: bright dashes sliding along the lanes
            b += f'<path class="car" style="animation-delay:-{r * .9:.1f}s" d="{d}" stroke="{PAL["amber"] if r == 4 else PAL["ice"]}" stroke-width="1.6" stroke-linecap="round" pathLength="100"/>'
    out = ''; peak = None
    for d, n_, w, r in sorted(ds, key=lambda v: (v[2], v[3])):
        lv = level(n_, maxn); h = 1.6 + (hmax * n_ / max(1, maxn) if n_ else 0); col = LEVELS[lv] if n_ else '#0d2230'
        hot = bool(n_) and n_ == maxn and peak is None
        if hot: col = PAL['amber']
        x0, y0 = P(w + g / 2, r + g / 2); ux, uy = U[0] * (1 - g), U[1] * (1 - g); vx, vy = V[0] * (1 - g), V[1] * (1 - g)
        A, B, C, D = (x0, y0), (x0 + ux, y0 + uy), (x0 + ux + vx, y0 + uy + vy), (x0 + vx, y0 + vy)
        t = lambda p: (p[0], p[1] - h)
        pts = lambda arr: ' '.join(f'{n(px)},{n(py)}' for px, py in arr)
        if not n_:
            out += f'<polygon points="{pts([t(A), t(B), t(C), t(D)])}" fill="{col}" fill-opacity=".85"><title>{d}: 0 contributions</title></polygon>'
            continue
        fr, rt = shade(col, .66), shade(col, .42)
        if lv >= 3:
            gx_, gy_ = (A[0] + C[0]) / 2, (A[1] + C[1]) / 2
            out += f'<ellipse cx="{n(gx_)}" cy="{n(gy_)}" rx="28" ry="10" fill="{col}" fill-opacity=".22" filter="url(#glow2)"/>'
        out += (f'<g class="bd" style="animation-delay:{w * .028 + r * .01:.2f}s"><title>{d}: {n_} contributions</title>'
                f'<polygon points="{pts([D, C, t(C), t(D)])}" fill="{fr}"/><polygon points="{pts([B, C, t(C), t(B)])}" fill="{rt}"/>'
                f'<polygon points="{pts([t(A), t(B), t(C), t(D)])}" fill="{col}"/></g>')
        if hot:
            peak = ((t(A)[0] + t(C)[0]) / 2, (t(A)[1] + t(C)[1]) / 2)
    b += f'<g>{out}</g>'
    if peak:
        b += (f'<circle class="bc" cx="{n(peak[0])}" cy="{n(peak[1] - 6)}" r="5" fill="none" stroke="{PAL["amber"]}" stroke-width="1.5"/>'
              f'<path d="M{n(peak[0])} {n(peak[1] - 8)}V{n(peak[1] - 34)}" stroke="{PAL["amber"]}" stroke-opacity=".7" stroke-dasharray="2 4"/>')
    css = (COMMON_CSS + '.bd{transform-box:fill-box;transform-origin:50% 100%;animation:rise .8s cubic-bezier(.2,.9,.2,1) both}'
           '@keyframes rise{from{transform:scaleY(0);opacity:0}}.tw{animation:tw 5s ease-in-out infinite;opacity:.6}@keyframes tw{50%{opacity:.1}}'
           '.car{stroke-dasharray:5 95;animation:car 5s linear infinite}@keyframes car{from{stroke-dashoffset:5}to{stroke-dashoffset:-100}}'
           '.bc{transform-box:fill-box;transform-origin:center;animation:bc 2.4s ease-out infinite}@keyframes bc{0%{transform:scale(.6);opacity:1}100%{transform:scale(3);opacity:0}}')
    b += run('Each building represents one day. Taller buildings indicate more contributions.', 31, H - 22, 15, 'ui', PAL['mute'])
    b += brackets(12, 12, W - 24, H - 24, 18, PAL['teal'], 1.4, .4)
    return document(W, H, 'Isometric contribution city', b, css)


# --------------------------------------------------------------------------- snake frame
HUD_MARK = 'data-hud-frame="2"'


def restyle_snake(svg):
    """Force the snake onto the profile palette (snk exposes its colours as CSS variables)."""
    pal = {'cb': '#02060b00', 'cs': PAL['ember'], 'ce': LEVELS[0], 'c0': LEVELS[0], 'c1': LEVELS[1], 'c2': LEVELS[2], 'c3': LEVELS[3], 'c4': LEVELS[4]}
    return re.sub(r'--(cb|cs|ce|c[0-4]):#[0-9a-fA-F]+', lambda m: f'--{m.group(1)}:{pal[m.group(1)]}', svg)


def snake_frame(raw, title='CONTRIBUTION SNAKE'):
    """Wrap a Platane/snk SVG in the profile card. Idempotent: an already framed file is returned unchanged."""
    if HUD_MARK in raw[:600]: return raw
    m = re.match(r'\s*(?:<\?xml[^>]*\?>\s*)?<svg\b([^>]*)>(.*)</svg>\s*$', raw, re.S)
    if not m: raise ValueError('Not an SVG document')
    attrs, inner = m.groups()
    vb = re.search(r'viewBox="([^"]+)"', attrs); sw, sh = (float(v) for v in vb.group(1).split()[2:4])
    W = 960; scale = min(1.0, (W - 60) / sw); ph = sh * scale; H = int(104 + ph + 24)
    inner = restyle_snake(inner)
    b = card(W, H, c=22) + head(W, title, 'Generated from GitHub activity', 'SNK / GITHUB')
    b += (f'<svg x="{n((W - sw * scale) / 2)}" y="100" width="{n(sw * scale)}" height="{n(ph)}" viewBox="{vb.group(1)}">{inner}</svg>')
    b += brackets(12, 12, W - 24, H - 24, 18, PAL['ember'], 1.4, .4)
    doc = document(W, H, 'Animated contribution snake generated from GitHub activity', b, COMMON_CSS)
    return doc.replace('<svg ', f'<svg {HUD_MARK} ', 1)


# --------------------------------------------------------------------------- IO / entry point
def save(name, content):
    ET.fromstring(content); OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name; tmp = p.with_suffix('.tmp'); tmp.write_text(content, encoding='utf-8'); tmp.replace(p)


def frame_snake():
    p = OUT / 'snake.svg'
    if p.is_file(): save('snake.svg', snake_frame(p.read_text(encoding='utf-8')))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'analytics'
    if mode == 'snake-frame': frame_snake(); return
    user = os.environ.get('PROFILE_USER', 'TanushRaina'); token = os.environ['GITHUB_TOKEN']; cal = fetch_calendar(user, token)
    if mode == 'snake-static': save('snake-static.svg', calendar_svg(cal, 'STATIC CONTRIBUTION GRID')); return
    repos, langs = fetch_repos(user, token); stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    for name, content in [('dashboard.svg', dashboard(cal, repos, stamp)), ('languages.svg', language_svg(langs)),
                          ('city.svg', city_svg(cal))]: save(name, content)


if __name__ == '__main__': main()
