"""Insert only successfully generated assets; preserve the rest of README."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
BLOCKS = {
    'analytics': '''[View my GitHub contribution calendar and repository activity](https://github.com/TanushRaina#js-contribution-activity)

<p align="center"><img src="assets/animations/dashboard.svg" width="100%" alt="GitHub analytics: visible annual contributions, streaks and repository statistics"></p>

<p align="center"><img src="assets/animations/languages.svg" width="100%" alt="Most-used languages by bytes in owned, public, non-fork repositories"></p>

<p align="center"><img src="assets/animations/city.svg" width="100%" alt="Isometric contribution calendar: column height indicates daily contributions"></p>

Figures are refreshed daily using GitHub data. Contributions reflect visibility to the workflow token; language totals are code bytes, not skill levels.''',
    'snake': '''<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/animations/snake-static.svg">
  <img src="assets/animations/snake.svg" width="100%" alt="Animated contribution snake generated from GitHub activity">
</picture>

[Static contribution grid](assets/animations/snake-static.svg) · [Native GitHub calendar](https://github.com/TanushRaina#js-contribution-activity)''',
}
FILES = {'analytics': ['dashboard.svg','languages.svg','city.svg'], 'snake': ['snake-static.svg', 'snake.svg']}
def update(kind):
    for f in FILES[kind]:
        p=ROOT/'assets/animations'/f
        if not p.is_file() or not p.stat().st_size: raise ValueError(f'Missing generated image: {f}')
    p=ROOT/'README.md'; s=p.read_text(encoding='utf-8'); a=f'<!-- {kind}:start -->'; b=f'<!-- {kind}:end -->'
    if s.count(a)!=1 or s.count(b)!=1 or s.index(a)>=s.index(b): raise ValueError('Invalid README markers')
    p.write_text(s.split(a)[0]+a+'\n'+BLOCKS[kind]+'\n'+b+s.split(b)[1],encoding='utf-8')
if __name__=='__main__': update(sys.argv[1])
