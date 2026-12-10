#!/usr/bin/env python3
"""Rebuild every static SVG under assets/ from code.

    python3 design/build_assets.py

Needs only the standard library. Edit colours/typography in scripts/hud.py, copy and
layout in design/scenes.py and design/cards.py, then run this and commit the result.
The daily-refreshing analytics (assets/animations/*) are built separately by
scripts/generate_activity.py inside GitHub Actions, using the same design system.

Optional, only to change the look of the atmospheric raster layers or the typefaces:
    design/make_backdrops.py   (numpy, scipy, pillow)  ->  design/backdrops/*.webp, grain.png
    design/make_typeface.py    (fonttools)             ->  scripts/typeface.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scenes  # noqa: E402
from common import ASSETS, PAL, save  # noqa: E402

ICONS = json.loads((Path(__file__).with_name('brand_icons.json')).read_text())


def build():
    save('header.svg', scenes.hero())
    save('animations/typing.svg', scenes.typing())
    save('terminal.svg', scenes.terminal())
    for idx, title, tag, anchor, _, icon, accent in scenes.SECTIONS:
        save(f'sections/{idx}-{anchor}.svg', scenes.section(idx, title, tag, icon, accent))
    for i, (idx, _, _, anchor, label, _, _) in enumerate(scenes.SECTIONS):
        save(f'nav/{anchor}.svg', scenes.nav(idx, label, i))
    save('roadmap.svg', scenes.roadmap())
    save('footer.svg', scenes.footer())
    save('connect/github.svg', scenes.connect('GitHub', PAL['teal'], 'path', ICONS['github']))
    save('connect/linkedin.svg', scenes.connect('LinkedIn', PAL['azure'], 'path', ICONS['linkedin']))
    save('connect/portfolio.svg', scenes.connect('Portfolio source', PAL['violet'], '</>', None))
    try:
        import cards
    except ImportError:
        return
    cards.build(ICONS)


if __name__ == '__main__':
    build()
