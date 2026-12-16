"""Reproduce the experiment readout with Python 3.10+ and SQLite."""
import csv
import json
import math
import sqlite3
from pathlib import Path
from statistics import NormalDist

BASE = Path(__file__).resolve().parent
OUT = BASE / 'results'


def summarize(path):
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    try:
        db.execute("""CREATE TABLE frequency(
          arm TEXT NOT NULL CHECK(arm IN ('gate_30','gate_40')),
          d1 INTEGER NOT NULL CHECK(d1 IN (0,1)),
          d7 INTEGER NOT NULL CHECK(d7 IN (0,1)),
          rounds INTEGER NOT NULL CHECK(rounds>=0),
          players INTEGER NOT NULL CHECK(players>0),
          PRIMARY KEY(arm,d1,d7,rounds))""")
        with open(path, encoding='utf8', newline='') as f:
            rows = csv.DictReader(f)
            db.executemany('INSERT INTO frequency VALUES(?,?,?,?,?)',
                ((r['arm'],int(r['d1']),int(r['d7']),int(r['rounds']),int(r['players']))
                 for r in rows))
        db.executescript((BASE / 'metrics.sql').read_text(encoding='utf8'))
        arms = [dict(r) for r in db.execute('SELECT * FROM outcomes ORDER BY arm')]
        games = [dict(r) for r in db.execute('SELECT * FROM engagement ORDER BY arm')]
        if len(arms) != 2 or sum(x['assigned'] for x in arms) != 90189:
            raise ValueError('Incomplete experiment snapshot')
        return arms, games
    finally:
        db.close()


def compare(a, b, metric):
    """B minus A. Unpooled normal CI and pooled two-sided null test."""
    na, nb = a['assigned'], b['assigned']
    xa, xb = a[metric], b[metric]
    ra, rb, pooled = xa/na, xb/nb, (xa+xb)/(na+nb)
    se = math.sqrt(ra*(1-ra)/na + rb*(1-rb)/nb)
    null_se = math.sqrt(pooled*(1-pooled)*(1/na+1/nb))
    diff = rb-ra
    half = NormalDist().inv_cdf(.975)*se
    p = math.erfc(abs(diff/null_se)/math.sqrt(2)) if null_se else 1.0
    return dict(metric=metric, rate_30=ra, rate_40=rb, diff_pp=100*diff,
                lower_pp=100*(diff-half), upper_pp=100*(diff+half),
                p_two_sided=p, per_10000=10000*diff)


def sample_split(na, nb, expected_a=.50):
    """Pearson chi-square test conditional on a hypothesized traffic split."""
    total = na + nb
    score = (na-total*expected_a)**2/(total*expected_a*(1-expected_a))
    return dict(assumed_share_30=expected_a, actual_share_30=na/total,
                chi_square=score, p_value=math.erfc(math.sqrt(score/2)))


def build():
    arms, engagement = summarize(BASE / 'data' / 'frequencies.csv')
    effects = [compare(*arms, field) for field in ('returned_d7','returned_d1')]
    allocation = [sample_split(arms[0]['assigned'],arms[1]['assigned'],s)
                  for s in (.50, .495, .505)]
    return dict(arms=arms, effects=effects, allocation=allocation, engagement=engagement)


def main():
    OUT.mkdir(exist_ok=True)
    data = build()
    for name, rows in data.items():
        with (OUT / f'{name}.csv').open('w', encoding='utf8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    import chart
    chart.save(data['effects'])
    template = (BASE / 'template.html').read_text(encoding='utf8')
    (BASE / 'report.html').write_text(template.replace('__RESULTS__', json.dumps(data)), encoding='utf8')
    for row in data['effects']:
        print('{metric}: {diff_pp:+.3f} pp, 95% CI [{lower_pp:.3f}, {upper_pp:.3f}]'.format(**row))


if __name__ == '__main__':
    main()
