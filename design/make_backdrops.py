#!/usr/bin/env python3
"""Render the atmospheric raster layers used under the hero and footer (film grain baked in).

Only needed when you want to change the look of the backdrops. The results are committed
to design/backdrops/ and embedded as data: URIs by the SVG builders, so a normal rebuild
needs nothing but the standard library.

    pip install numpy scipy pillow
    python3 design/make_backdrops.py

Everything is seeded, so the output is identical on every run.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent / 'backdrops'
HEX = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255.0


def fbm(h, w, seed, base=140, octaves=6, gain=.52):
    """Fractal noise in 0..1, built from gaussian-filtered white noise."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        layer = gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), base / (2 ** o), mode='wrap')
        layer /= layer.std() + 1e-6
        out += layer * amp; tot += amp; amp *= gain
    out /= tot
    return np.clip(out * .5 + .5, 0, 1)


def ridged(n):
    """Filament-like structure: bright thin ridges where noise crosses its midline."""
    return (1 - np.abs(n * 2 - 1)) ** 3


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blob(h, w, cx, cy, rx, ry, power=2.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - cx * w) / (rx * w)) ** 2 + ((yy - cy * h) / (ry * h)) ** 2
    return np.exp(-(d ** (power / 2)))


def shafts(h, w, cx, cy, specs, reach):
    """Volumetric light shafts fanning out from (cx, cy), in pixels."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    dist = np.sqrt(dx * dx + dy * dy) + 1e-3
    ang = np.degrees(np.arctan2(-dy, dx))                       # 0 = right, counter-clockwise, y up
    out = np.zeros((h, w), np.float32)
    for a, spread, gain in specs:
        d = (ang - a + 180) % 360 - 180
        out += np.exp(-(d / spread) ** 2) * gain
    return out * np.clip(1 - dist / reach, 0, 1) ** 1.3


def stars(h, w, seed, count, bright=1.0):
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w), np.float32)
    xs, ys = rng.integers(0, w, count), rng.integers(0, h, count)
    mag = rng.random(count) ** 6
    img[ys, xs] = .25 + .75 * mag
    big = mag > .86
    img = np.maximum(img, gaussian_filter(np.where(np.isin(np.arange(w), xs[big])[None, :] & False, 0, 0), 1))
    soft = np.zeros_like(img); soft[ys[big], xs[big]] = mag[big]
    return np.clip(img * bright + gaussian_filter(soft, 2.2) * 5.0, 0, 1)


def finish(rgb, vignette=.55):
    h, w, _ = rgb.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - vignette * (((xx / w - .5) * 1.5) ** 2 + ((yy / h - .5) * 1.7) ** 2)
    rgb = rgb * np.clip(v, 0, 1)[..., None]
    rgb = rgb / (1 + rgb * .9)               # filmic shoulder
    rgb = np.power(np.clip(rgb * 1.15, 0, 1), 1.12)
    return (np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8)


def hero(W=1920, H=880):
    teal, violet, ember, azure = HEX('#2de2d0'), HEX('#6f5cff'), HEX('#ff8a3c'), HEX('#3b9cff')
    base = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    base += HEX('#010409') * (1 - yy) + HEX('#04101a') * yy
    n1, n2, n3 = fbm(H, W, 11, 170, 7), fbm(H, W, 23, 90, 6), fbm(H, W, 37, 240, 5)
    mask = blob(H, W, .78, .46, .52, .74, 2.2)                # kept clear behind the title on the left
    fil = ridged(n1) * smooth(n3, .30, .70)                      # luminous filaments
    haze = smooth(n3, .42, .85) * mask
    dust = 1 - .8 * smooth(n2, .52, .82)
    base += (teal * .30 + azure * .08) * (fil * mask * dust)[..., None] * 1.7
    base += (azure * .16 + violet * .12) * (haze * dust)[..., None] * 1.0
    base += violet * (ridged(n2) * smooth(n1, .4, .8) * blob(H, W, .93, .14, .30, .40))[..., None] * .55
    base += violet * (haze * blob(H, W, .62, .90, .30, .22))[..., None] * .22
    # warm horizon glare, low on the right: the teal-and-orange split of a film grade
    base += ember * (blob(H, W, .99, .99, .42, .32, 1.7) * (.45 + .55 * smooth(n1, .3, .7)))[..., None] * .60
    base += HEX('#ffd9a8') * blob(H, W, .985, .99, .07, .07, 1.5)[..., None] * .22
    base += teal * blob(H, W, .80, .50, .16, .34, 2.0)[..., None] * .10   # bloom behind the lattice
    sh = shafts(H, W, .8333 * W, .4909 * H, [(196, 5, 1), (214, 3, .8), (172, 4, .7), (232, 6, .55), (150, 3, .5), (252, 3.5, .45)], .58 * W)
    base += teal * sh[..., None] * .34
    s = stars(H, W, 5, 620)
    base += (s * (1 - .8 * haze))[..., None] * np.array([.8, .93, 1.0], np.float32) * .9
    return finish(base, .75)


def footer(W=1920, H=540):
    teal, violet, ember = HEX('#2de2d0'), HEX('#6f5cff'), HEX('#ff8a3c')
    base = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    base += HEX('#010409') * (1 - yy) + HEX('#05111b') * yy
    n1, n2 = fbm(H, W, 71, 160, 7), fbm(H, W, 83, 100, 6)
    horizon = .72
    glow = blob(H, W, .5, horizon, .50, .26, 1.8)
    base += ember * (glow * (.4 + .6 * smooth(n1, .35, .75)))[..., None] * .46
    base += violet * (ridged(n2) * blob(H, W, .5, .50, .46, .34, 2.2))[..., None] * .42
    base += teal * (ridged(n1) * blob(H, W, .10, .28, .20, .38))[..., None] * .22
    base += HEX('#ffe0b8') * blob(H, W, .5, horizon, .07, .05, 1.5)[..., None] * .40
    base *= (yy < horizon + .015) * 1.0 + (yy >= horizon + .015) * .5       # ground drops into shadow
    s = stars(H, W, 9, 420) * (np.linspace(1, 0, H, dtype=np.float32)[:, None] ** .8)
    base += s[..., None] * np.array([.8, .93, 1.0], np.float32) * .9
    return finish(base, .6)


def deliver(arr, w, h, seed, sigma=1.6):
    """Downsample the 2x render to the size the SVG draws it at (no per-frame resampling in the browser)
    and bake in fine film grain, which also hides banding in the dark gradients."""
    im = Image.fromarray(arr).resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(seed)
    a += rng.normal(0, sigma, a.shape[:2])[..., None] * (.4 + a.mean(axis=2, keepdims=True) / 90)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name, arr, size, q in (('hero', hero(), (960, 440), 80), ('footer', footer(), (960, 270), 80)):
        deliver(arr, *size, seed=len(name)).save(OUT / f'{name}.webp', 'WEBP', quality=q, method=6)
        print(name, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')
