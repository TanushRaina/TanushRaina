#!/usr/bin/env python3
"""Check that every SVG is safe and reliable inside a GitHub README. Standard library only.

    python3 scripts/lint_assets.py                 lint every SVG under assets/ and the README references
    python3 scripts/lint_assets.py assets/animations   lint one folder (used by the daily workflows)

GitHub shows README images in a sandbox without scripts, web fonts or network access, so the
rules below catch the things that silently break there.
"""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 450_000
FORBIDDEN = ('<script', '<foreignObject', '<iframe', '@import', '@font-face', 'javascript:')
ALLOWED_HREF = re.compile(r'^(#|data:image/(png|webp|jpeg);base64,)')


def lint_svg(path):
    """Return a list of problems for one SVG file."""
    problems = []
    raw = path.read_text(encoding='utf-8')
    if len(raw.encode()) > MAX_BYTES:
        problems.append(f'larger than {MAX_BYTES // 1000} KB')
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        return [f'not well-formed XML: {e}']
    low = raw.lower()
    problems += [f'contains {tok}' for tok in FORBIDDEN if tok.lower() in low]
    if not (root.get('viewBox') and root.get('width') and root.get('height')):
        problems.append('missing width, height or viewBox')
    if root.find('{http://www.w3.org/2000/svg}title') is None:
        problems.append('missing <title> (screen readers)')
    for el in root.iter():
        for k, v in el.attrib.items():
            if k.lower().startswith('on'):
                problems.append(f'event handler attribute {k}')
            if k.endswith('href') and not ALLOWED_HREF.match(v):
                problems.append(f'external reference {v[:60]}')
        if el.tag.endswith('}image') or el.tag == 'image':
            pass
    for url in re.findall(r'url\(\s*([^)]+?)\s*\)', raw):
        if not url.startswith(('#', "'#", '"#')):
            problems.append(f'url() outside the document: {url[:60]}')
    return problems


def lint_readme(readme, root=ROOT):
    """Every image exists and has alt text; every in-page anchor resolves."""
    text = readme.read_text(encoding='utf-8')
    problems = []
    for tag in re.findall(r'<img\b[^>]*>', text):
        src = re.search(r'src="([^"]+)"', tag); alt = re.search(r'alt="([^"]*)"', tag)
        if not src or not (root / src.group(1)).is_file():
            problems.append(f'README image missing: {src.group(1) if src else tag[:60]}')
        if not alt or not alt.group(1).strip():
            problems.append(f'README image without alt text: {src.group(1) if src else tag[:60]}')
    for src in re.findall(r'srcset="([^"]+)"', text):
        if not (root / src).is_file():
            problems.append(f'README srcset missing: {src}')
    anchors = set(re.findall(r'<a id="([^"]+)"', text))
    for ref in re.findall(r'href="#([^"]+)"', text):
        if ref not in anchors:
            problems.append(f'README anchor #{ref} has no target')
    return problems


def main(argv):
    target = ROOT / (argv[0] if argv else 'assets')
    bad = 0
    for f in sorted(target.rglob('*.svg')):
        for p in lint_svg(f):
            print(f'{f.relative_to(ROOT)}: {p}'); bad += 1
    if not argv:
        for p in lint_readme(ROOT / 'README.md'):
            print(f'README.md: {p}'); bad += 1
    print('lint: ok' if not bad else f'lint: {bad} problem(s)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
