"""Compare next-day hourly rental forecasts on calendar-aligned histories."""
import csv
import json
import sqlite3
from datetime import date
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent
OUT = BASE / 'results'
METHODS = ['last_week','four_weeks','day_type']


class Median:
    """SQLite ignores NULLs in aggregates. Treat a recorded zero as a value."""
    def __init__(self):
        self.data = []

    def step(self, x):
        if x is not None:
            self.data.append(x)

    def finalize(self):
        return median(self.data) if self.data else None


def validate(r):
    d = date.fromisoformat(r['dteday'])
    hr, wd, holiday, work, casual, registered, cnt = (
        int(r[k]) for k in 'hr weekday holiday workingday casual registered cnt'.split())
    if d.year not in (2011,2012) or hr not in range(24):
        raise ValueError('Invalid date or hour')
    if wd != (d.weekday()+1)%7 or holiday not in (0,1) or work != int(0<wd<6 and not holiday):
        raise ValueError(f'Inconsistent calendar for {d}')
    if min(casual,registered)<0 or cnt != casual+registered:
        raise ValueError(f'Rental total fails reconciliation for {d} {hr}')
    return d.isoformat(),hr,wd,work,cnt


def load(path):
    con = sqlite3.connect(':memory:')
    con.row_factory = sqlite3.Row
    con.create_aggregate('MEDIAN',1,Median)
    con.execute("""CREATE TABLE rentals(
        dteday TEXT,hr INT,weekday INT,workingday INT,cnt INT,
        PRIMARY KEY(dteday,hr))""")
    with path.open(encoding='utf-8-sig', newline='') as f:
        con.executemany('INSERT INTO rentals VALUES(?,?,?,?,?)',
                        (validate(r) for r in csv.DictReader(f)))
    if con.execute('SELECT COUNT(*) FROM rentals').fetchone()[0] != 17379:
        raise ValueError('Expected 17,379 recorded hours in this snapshot')
    con.executescript((BASE/'forecasts.sql').read_text(encoding='utf8'))
    bad = con.execute("""SELECT COUNT(*) FROM scored WHERE latest_input>=day OR
        last_week IS NULL OR four_weeks IS NULL OR day_type IS NULL""").fetchone()[0]
    if bad:
        raise ValueError('Some predictions lack valid history')
    return con


def query(con, sql, args=()):
    return [dict(r) for r in con.execute(sql,args)]


def select_method(con):
    return con.execute("""SELECT method FROM scorecard
                          WHERE period='validation' AND mae_rank=1""").fetchone()[0]


def build():
    con = load(BASE/'data'/'hour.csv')
    try:
        winner = select_method(con)
        scores = query(con, 'SELECT * FROM scorecard ORDER BY period DESC,mae_rank')
        hours = query(con, 'SELECT * FROM scored ORDER BY day,hour')
        months = query(con, """SELECT substr(day,1,7) AS month,method,COUNT(*) AS hours,
            AVG(ABS(actual-forecast)) AS mae, AVG(forecast-actual) AS bias,
            1.0*SUM(ABS(actual-forecast))/SUM(actual) AS wape FROM predictions
            GROUP BY month,method ORDER BY month,method""")
        # Compare only equal timestamp sets, then repeat for unfilled pairs.
        paired = query(con, f"""SELECT period, COUNT(*) AS hours,
            AVG(ABS(actual-last_week)) AS base_mae,
            AVG(ABS(actual-{winner})) AS chosen_mae
            FROM scored WHERE fallback=0 GROUP BY period ORDER BY period DESC""")
        daily = query(con, f"""SELECT day, COUNT(*) AS hours, SUM(actual) AS rentals,
            AVG(ABS(actual-last_week)) AS base_mae,
            AVG(ABS(actual-{winner})) AS chosen_mae,
            AVG({winner}-actual) AS bias
            FROM scored WHERE period='test' GROUP BY day ORDER BY chosen_mae DESC,day""")
        return winner, dict(scores=scores, forecasts=hours, monthly=months,
                            exact_pairs=paired, daily_audit=daily)
    finally:
        con.close()


def main():
    OUT.mkdir(exist_ok=True)
    winner, tables = build()
    for key, rows in tables.items():
        with (OUT/f'{key}.csv').open('w', encoding='utf8', newline='') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    fields = ['day','hour','work','actual',*METHODS,'fallback']
    chart = [[r[k] for k in fields] for r in tables['forecasts'] if r['period']=='test']
    data = dict(winner=winner, scores=tables['scores'], hours=chart)
    import chart
    chart.save(tables['monthly'])
    template = (BASE/'template.html').read_text(encoding='utf8')
    (BASE/'report.html').write_text(template.replace('__RESULTS__',json.dumps(data)), encoding='utf8')
    print('Selected on January–June MAE:',winner)
    for r in tables['scores']:
        print('{period:10s}  {method:12s}  MAE {mae:.2f}, WAPE {wape:.2%}'.format(**r))


if __name__ == '__main__':
    main()
