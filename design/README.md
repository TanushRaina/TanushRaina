# Design source

Every image in `assets/` is generated from code here, so the whole look can be changed in one place.

| Want to change | Edit | Then run |
| --- | --- | --- |
| Colours, glass panels, glow, shared look | `scripts/hud.py` | `python3 design/build_assets.py` |
| Hero, terminal, chapter plates, nav, roadmap, footer | `design/scenes.py` | `python3 design/build_assets.py` |
| Project, toolkit and credential cards | `design/cards.py` | `python3 design/build_assets.py` |
| Card illustrations | `design/art.py` | `python3 design/build_assets.py` |
| The rotating 3D lattice in the hero | `design/lattice.py` | `python3 design/build_assets.py` |
| Nebula / horizon backdrops (needs numpy, scipy, pillow) | `design/make_backdrops.py` | `python3 design/make_backdrops.py` |
| Typefaces (needs fonttools) | `design/make_typeface.py` | see its docstring |
| Daily analytics panels | `scripts/generate_activity.py` | refreshed by GitHub Actions |

Why text is drawn as outlines: GitHub shows README images in a sandbox with no web fonts,
so outlined glyphs (`scripts/typeface.json`) look identical everywhere.

Why the hero rotates without scripts: `lattice.py` precomputes the perspective projection for
36 camera angles and cycles them with SVG `<animate>`; viewers who prefer reduced motion get a
still frame instead (`.rm-m` / `.rm-s` groups, see `scripts/hud.py`).

Checks: `python3 -m unittest discover -s scripts -p 'test_*.py'` and `python3 scripts/lint_assets.py`
(the `Validate profile` workflow runs both, and also fails if committed art differs from the builders).
