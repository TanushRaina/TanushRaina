"""Regenerate scripts/typeface.json (glyph outlines) from open-source fonts.

Only needed when you want to change the typefaces. The profile art itself is built
from the JSON, so the fonts never ship with the repo and nothing is fetched at
render time (GitHub's SVG sandbox blocks web fonts, so text is drawn as outlines).

    pip install fonttools
    npm install @fontsource/michroma @fontsource/space-grotesk @fontsource/jetbrains-mono
    python3 design/make_typeface.py path/to/node_modules/@fontsource

Fonts are licensed under the SIL Open Font License 1.1:
Michroma (c) Vernon Adams, Space Grotesk (c) Florian Karsten, JetBrains Mono (c) The JetBrains Mono Project Authors.
"""
import json
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

UPM = 1000
CHARS = [chr(c) for c in range(32, 127)] + list('—–·•’“”…×°')
FACES = {            # name -> (fontsource package, file)
    'disp':  ('michroma', 'michroma-latin-400-normal.woff'),            # wide aerospace display
    'ui':    ('space-grotesk', 'space-grotesk-latin-500-normal.woff'),  # interface text
    'uib':   ('space-grotesk', 'space-grotesk-latin-700-normal.woff'),  # emphasis
    'mono':  ('jetbrains-mono', 'jetbrains-mono-latin-400-normal.woff'),  # code and readouts
    'monob': ('jetbrains-mono', 'jetbrains-mono-latin-700-normal.woff'),
}


class Rec(BasePen):
    """Record outlines as absolute M/L/Q/C/Z commands in 1000-unit em space."""
    def __init__(self, gs, k):
        super().__init__(gs); self.k = k; self.out = []

    def _p(self, *pts):
        return ' '.join(f'{round(v * self.k)}' for pt in pts for v in pt)

    def _moveTo(self, p): self.out.append('M ' + self._p(p))
    def _lineTo(self, p): self.out.append('L ' + self._p(p))
    def _curveToOne(self, a, b, c): self.out.append('C ' + self._p(a, b, c))
    def _qCurveToOne(self, a, b): self.out.append('Q ' + self._p(a, b))
    def _closePath(self): self.out.append('Z')


def main(root):
    root = Path(root)
    faces = {}
    for name, (pkg, fn) in FACES.items():
        font = TTFont(root / pkg / 'files' / fn)
        gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font['hmtx']
        k = UPM / font['head'].unitsPerEm
        os2 = font['OS/2']
        face = {'cap': round(getattr(os2, 'sCapHeight', 700) * k) or 700, 'adv': {}, 'd': {}}
        for ch in CHARS:
            g = cmap.get(ord(ch))
            if not g:
                continue
            face['adv'][ch] = round(hmtx[g][0] * k)
            pen = Rec(gs, k); gs[g].draw(pen)
            if pen.out:
                face['d'][ch] = ' '.join(pen.out)
        faces[name] = face
        print(name, len(face['d']), 'glyphs')
    out = Path(__file__).resolve().parents[1] / 'scripts' / 'typeface.json'
    out.write_text(json.dumps({'upm': UPM, 'faces': faces}, separators=(',', ':'), ensure_ascii=False))
    print('wrote', out, out.stat().st_size, 'bytes')


if __name__ == '__main__':
    main(sys.argv[1])
