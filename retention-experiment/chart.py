"""Generate a GitHub preview directly from the effect estimates."""
from pathlib import Path


def save(results):
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="366" viewBox="0 0 960 366">
<title>Return-rate differences for day seven and day one</title>
<rect width="960" height="366" rx="15" fill="#f3f7f6"/>
<g font-family="Arial, sans-serif" fill="#16353d">
<text x="38" y="49" font-size="26" font-weight="bold">Fewer players returned on day seven with the later gate</text>
<text x="38" y="82" font-size="17" fill="#50676c">Level 40 minus level 30, in percentage points. Lines show 95% confidence intervals.</text>''']
    def x(v):
        return 190 + (v+1.5)*300
    for t in [-1.5,-1,-.5,0,.5]:
        line = '#657e85' if t==0 else '#cedbd9'
        parts.append(f'<path d="M{x(t)} 115v156" stroke="{line}" stroke-width="1.5"/>')
        parts.append(f'<text x="{x(t)}" y="298" text-anchor="middle" font-size="16">{t}</text>')
    for i, r in enumerate(results):
        y = 150+82*i
        col = ['#aa472f','#59688d'][i]
        l,u,c = (x(r[f]) for f in ('lower_pp','upper_pp','diff_pp'))
        parts.append(f'''<text x="38" y="{y+6}" font-weight="bold" font-size="20">Day {7 if i==0 else 1}</text>
<path d="M{l} {y}H{u}M{l} {y-9}v18M{u} {y-9}v18" stroke="{col}" stroke-width="4"/>
<circle cx="{c}" cy="{y}" r="10" stroke="#fff" stroke-width="3" fill="{col}"/>
<text x="922" y="{y+6}" text-anchor="end" fill="{col}" font-size="21" font-weight="bold">{r['diff_pp']:+.2f} pp</text>''')
    parts.append('''<text x="38" y="338" font-size="15" fill="#50676c">Cookie Cats A/B test   /   90,189 assigned players   /   Check the intended traffic split before rollout.</text></g></svg>''')
    (Path(__file__).parent/'results'/'retention.svg').write_text(''.join(parts), encoding='utf8')
