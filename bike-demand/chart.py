"""Generate a GitHub preview from the monthly results."""
from pathlib import Path


def save(monthly):
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="400" viewBox="0 0 960 400">
<title>Monthly forecast errors on later dates</title>
<rect width="960" height="400" rx="15" fill="#f3f7f6"/>
<g font-family="Arial, sans-serif" fill="#16353d">
<text x="38" y="48" font-size="26" font-weight="bold">The day-type median beat last week in all six test months</text>
<text x="38" y="82" font-size="17" fill="#50676c">Mean absolute error in rentals per hour. Lower is better.</text>
<rect x="594" y="69" width="14" height="14" rx="2" fill="#7a86ab"/><text x="618" y="82" font-size="17">Last week</text>
<rect x="746" y="69" width="14" height="14" rx="2" fill="#007465"/><text x="770" y="82" font-size="17">Day type</text>
<path d="M38 302H922" stroke="#bfd1ce"/>''']
    data = {(r['month'],r['method']):r['mae'] for r in monthly}
    for i, name in enumerate(['Jul','Aug','Sep','Oct','Nov','Dec']):
        x = 116+145*i
        parts.append(f'<text x="{x}" y="332" text-anchor="middle" font-size="17">{name}</text>')
        for j, method in enumerate(['last_week','day_type']):
            v=data[f'2012-{i+7:02d}',method]
            pos=x+(-24 if j==0 else 24)
            h=v*2.13
            col=['#7a86ab','#007465'][j]
            parts.append(f'''<rect x="{pos-20}" y="{302-h}" width="40" height="{h}" fill="{col}"/>
<text x="{pos}" y="{294-h}" text-anchor="middle" font-size="16" font-weight="bold">{v:.1f}</text>''')
    parts.append('''<text x="38" y="374" font-size="15" fill="#50676c">Capital Bikeshare   /   UCI Bike Sharing   /   4,376 observed hours from July through December 2012</text></g></svg>''')
    (Path(__file__).parent/'results'/'monthly.svg').write_text(''.join(parts), encoding='utf8')
