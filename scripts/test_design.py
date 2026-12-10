"""Smoke tests for the static art builders in design/ (they must stay buildable and deterministic)."""
import json
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'design'))
sys.path.insert(0, str(ROOT / 'scripts'))

import art  # noqa: E402
import cards  # noqa: E402
import lattice  # noqa: E402
import scenes  # noqa: E402
import hud  # noqa: E402

ICONS = json.loads((ROOT / 'design' / 'brand_icons.json').read_text())


class SceneTests(unittest.TestCase):
    def test_every_scene_is_well_formed_and_deterministic(self):
        builders = [scenes.hero, scenes.typing, scenes.terminal, scenes.footer, scenes.roadmap]
        for fn in builders:
            first = fn(); ET.fromstring(first)
            self.assertEqual(first, fn(), fn.__name__ + ' is not deterministic')
        for i, (idx, title, tag, _, label, icon, accent) in enumerate(scenes.SECTIONS):
            ET.fromstring(scenes.section(idx, title, tag, icon, accent)); ET.fromstring(scenes.nav(idx, label, i))
        ET.fromstring(scenes.connect('GitHub', hud.PAL['teal'], 'path', ICONS['github']))
        ET.fromstring(scenes.connect('Portfolio source', hud.PAL['violet'], '</>', None))

    def test_cards(self):
        for k, p in enumerate(cards.PROJECTS):
            ET.fromstring(cards.project_feature(p, k) if k == 0 else cards.project_tile(p, k))
        for d in cards.DATA_WORK: ET.fromstring(cards.data_tile(d))
        for cd in cards.CERTS: ET.fromstring(cards.cert(cd))
        ET.fromstring(cards.stack(ICONS))

    def test_all_stack_icons_exist(self):
        for _, _, items in cards.STACK:
            for name, key in items: self.assertIn(key, ICONS, name)

    def test_illustrations(self):
        for name, fn in art.ILLUSTRATIONS.items():
            body, css = fn(); self.assertTrue(body and css, name)


class LatticeTests(unittest.TestCase):
    def test_frames_close_the_loop_and_stay_in_frame(self):
        moving, still, grad = lattice.lattice(800, 216, 134)
        ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{moving}{still}{grad}</svg>')
        pts = lattice.sphere_points(48)
        a, b = lattice.project(pts[3], 0), lattice.project(pts[3], 2 * 3.141592653589793)
        self.assertAlmostEqual(a[0], b[0], 6); self.assertAlmostEqual(a[1], b[1], 6)
        for p in pts:
            x, y, _ = lattice.project(p, 1.0)
            self.assertLess(abs(x), 1.6); self.assertLess(abs(y), 1.6)

    def test_reduced_motion_twin_has_no_animation(self):
        _, still, _ = lattice.lattice(800, 216, 134)
        self.assertNotIn('<animate', still)


class TypefaceTests(unittest.TestCase):
    def test_every_character_used_in_copy_has_an_outline(self):
        texts = [l for l in scenes.TYPING_LINES] + [t[1] for t in scenes.SECTIONS] + ['Tanush Raina — B.Tech CSE (AI & ML)']
        for text in texts:
            for ch in text:
                if ch != ' ': self.assertTrue(hud.outline(ch, 0, 0, 20, 'ui'), repr(ch))


if __name__ == '__main__':
    unittest.main()
