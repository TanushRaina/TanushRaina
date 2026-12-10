"""Synthetic fixtures for tests only; never written to the profile's assets."""
import re
import unittest
from datetime import date, timedelta
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import hud
import update_readme
from generate_activity import (days, streaks, dashboard, language_svg, calendar_svg, city_svg,
                               snake_frame, restyle_snake, plural)
import lint_assets

ROOT = Path(__file__).resolve().parents[1]
RAW_SNAKE = ('<svg viewBox="-16 -32 880 192" width="880" height="192" xmlns="http://www.w3.org/2000/svg"><desc>x</desc>'
             '<style>:root{--cb:#1b1f230a;--cs:#67e8f9;--ce:#243047;--c0:#243047;--c1:#244875;--c2:#2563a5;--c3:#368fc3;--c4:#67e8f9}'
             '.c{fill:var(--ce)}</style><rect class="c" width="12" height="12"/></svg>')


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.start = date(2026, 1, 4)
        self.cal = {'totalContributions': 6, 'weeks': [{'contributionDays': [
            {'date': str(self.start + timedelta(days=i)), 'contributionCount': n} for i, n in enumerate([1, 2, 0, 3, 0, 0, 0])]}]}

    def test_streaks(self):
        self.assertEqual(streaks(days(self.cal), self.start + timedelta(days=2)), (2, 2))
        self.assertEqual(streaks(days(self.cal), self.start + timedelta(days=6)), (0, 2))

    def test_svg(self):
        repos = [{'stargazers_count': 3, 'forks_count': 1}] * 2
        for value in [dashboard(self.cal, [], 'fixture'), dashboard(self.cal, repos, 'fixture'),
                      language_svg(Counter({'A&B': 2, 'C': 1})), language_svg(Counter()),
                      language_svg(Counter({f'L{i}': i + 1 for i in range(12)})),
                      calendar_svg(self.cal), city_svg(self.cal)]:
            ET.fromstring(value)

    def test_zero(self):
        self.cal['totalContributions'] = 0
        for w in self.cal['weeks']:
            for d in w['contributionDays']: d['contributionCount'] = 0
        for fn in [calendar_svg, city_svg]: ET.fromstring(fn(self.cal))
        ET.fromstring(language_svg(Counter()))
        ET.fromstring(dashboard(self.cal, [], 'fixture'))
        self.assertEqual(streaks(days(self.cal), self.start + timedelta(days=6)), (0, 0))

    def test_plural(self):
        self.assertEqual(plural(1, 'day'), '1 day')
        self.assertEqual(plural(0, 'day'), '0 days')


class SnakeFrameTests(unittest.TestCase):
    def test_frame_is_valid_and_idempotent(self):
        framed = snake_frame(RAW_SNAKE)
        ET.fromstring(framed)
        self.assertIn('--cs:' + hud.PAL['ember'], framed)          # palette forced onto the profile colours
        self.assertEqual(snake_frame(framed), framed)             # re-running the workflow step is safe

    def test_rejects_non_svg(self):
        with self.assertRaises(ValueError): snake_frame('<html></html>')


class DesignSystemTests(unittest.TestCase):
    def test_text_width_and_anchor(self):
        self.assertGreater(hud.width('Tanush', 20, 'disp'), hud.width('Tan', 20, 'disp'))
        self.assertEqual(hud.width('', 20, 'ui'), 0)
        self.assertNotEqual(hud.outline('Hi', 100, 50, 20, 'ui', 'middle'), hud.outline('Hi', 100, 50, 20, 'ui'))

    def test_unknown_glyph_falls_back(self):
        self.assertTrue(hud.outline('\u00b7 \u2603', 0, 0, 20, 'disp') is not None)   # snowman is in no face: falls back to a space

    def test_document_is_xml(self):
        ET.fromstring(hud.document(100, 50, 'A & B', hud.run('A & B', 4, 20, 14)))


class GeneratedAssetSafetyTests(unittest.TestCase):
    """Whatever the daily workflows generate must pass the same lint as the committed art."""
    def test_generated_svgs_pass_lint(self):
        import tempfile
        start = date(2026, 1, 4)
        cal = {'totalContributions': 40, 'weeks': [{'contributionDays': [
            {'date': str(start + timedelta(days=7 * w + i)), 'contributionCount': (w * 3 + i * 5) % 9} for i in range(7)]} for w in range(20)]}
        repos = [{'stargazers_count': 2, 'forks_count': 1}] * 3
        langs = Counter({'Python': 900, 'TypeScript': 500, 'C': 20})
        with tempfile.TemporaryDirectory() as d:
            for name, svg in [('dashboard', dashboard(cal, repos, 'fixture')), ('languages', language_svg(langs)),
                              ('calendar', calendar_svg(cal)), ('city', city_svg(cal)), ('snake', snake_frame(RAW_SNAKE))]:
                f = Path(d) / f'{name}.svg'; f.write_text(svg, encoding='utf-8')
                self.assertEqual(lint_assets.lint_svg(f), [], name)

    def test_lint_catches_unsafe_svg(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'bad.svg'
            f.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1">'
                         '<script>alert(1)</script><image href="https://example.com/x.png"/></svg>', encoding='utf-8')
            found = ' '.join(lint_assets.lint_svg(f))
            self.assertIn('<script', found); self.assertIn('external reference', found); self.assertIn('<title>', found)


class ReadmeSyncTests(unittest.TestCase):
    """The daily workflows rewrite marked README blocks; the README must already match them."""
    def test_blocks_match_templates(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for kind, block in update_readme.BLOCKS.items():
            a, b = f'<!-- {kind}:start -->', f'<!-- {kind}:end -->'
            inner = readme.split(a)[1].split(b)[0]
            self.assertEqual(inner, '\n' + block + '\n', f'{kind} block drifted from update_readme.py')

    def test_every_referenced_asset_exists(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        refs = set(re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme)) | set(re.findall(r'\]\((assets/[^)]+)\)', readme))
        self.assertGreater(len(refs), 20)
        for ref in refs: self.assertTrue((ROOT / ref).is_file(), ref)

    def test_readme_lint_is_clean(self):
        self.assertEqual(lint_assets.lint_readme(ROOT / 'README.md'), [])

    def test_anchors_resolve(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for target in set(re.findall(r'href="#([a-z]+)"', readme)):
            self.assertIn(f'<a id="{target}"></a>', readme, target)


if __name__ == '__main__': unittest.main()
