"""Check the player file and save only joint frequencies, without IDs."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

BASE = Path(__file__).resolve().parent
URL = ('https://raw.githubusercontent.com/ryanschaub/'
       'Mobile-Games-A-B-Testing-with-Cookie-Cats/master/cookie_cats.csv')
SNAPSHOT = BASE / 'data' / 'frequencies.csv'


def group_rows(rows):
    counts, seen = Counter(), set()
    flags = {'True': 1, 'False': 0}
    for r in rows:
        uid = int(r['userid'])
        if uid in seen:
            raise ValueError(f'Duplicate user {uid}')
        seen.add(uid)
        arm, rounds = r['version'], int(r['sum_gamerounds'])
        if arm not in ('gate_30', 'gate_40') or rounds < 0:
            raise ValueError('Unknown arm or negative round count')
        if any(r[c] not in flags for c in ['retention_1', 'retention_7']):
            raise ValueError('Missing or invalid retention flag')
        counts[arm, flags[r['retention_1']], flags[r['retention_7']], rounds] += 1
    return counts


def prepare(path, out=SNAPSHOT):
    with open(path, encoding='utf-8-sig', newline='') as f:
        counts = group_rows(csv.DictReader(f))
    if sum(counts.values()) != 90189:
        raise ValueError('Unexpected number of players for this snapshot')
    with open(out, 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['arm', 'd1', 'd7', 'rounds', 'players'])
        for key, n in sorted(counts.items()):
            w.writerow([*key, n])
    print(f'{sum(counts.values()):,} unique players in {len(counts):,} cells')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv_file', nargs='?', help='Omit to download the public CSV')
    args = p.parse_args()
    if args.csv_file:
        prepare(args.csv_file)
    else:
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / 'players.csv'
            urlretrieve(URL, source)
            prepare(source)
