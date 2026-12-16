import csv
from datetime import date,timedelta
from statistics import median,mean
import unittest
import analyze as a


class ForecastChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.winner, cls.data = a.build()
        with (a.BASE/'data'/'hour.csv').open(encoding='utf8',newline='') as f:
            cls.source = {(date.fromisoformat(r['dteday']),int(r['hr'])):
                          (int(r['cnt']),int(r['workingday'])) for r in csv.DictReader(f)}

    def test_coverage_and_history(self):
        self.assertEqual(len(self.source),17379)
        self.assertEqual(len(self.data['forecasts']),8734)
        self.assertTrue(all(r['latest_input'] < r['day'] for r in self.data['forecasts']))
        self.assertEqual(len({(r['day'],r['hour']) for r in self.data['forecasts']}),8734)

    def test_all_sql_forecasts_against_calendar(self):
        # Derive every prediction from earlier observations without SQL.
        for r in self.data['forecasts']:
            d, h = date.fromisoformat(r['day']),r['hour']
            hist = {k:self.source.get((d-timedelta(days=k),h)) for k in range(1,29)}
            wd = [v[0] for k,v in hist.items() if v and k%7==0]
            same_type = [v[0] for v in hist.values() if v and v[1]==r['work']]
            self.assertEqual(self.source[d,h],(r['actual'],r['work']))
            self.assertEqual(median(same_type or wd),r['day_type'])
            self.assertEqual(median(wd or same_type),r['four_weeks'])
            self.assertEqual(int(hist[7] is None),r['fallback'])
            self.assertEqual(hist[7][0] if hist[7] else median(wd or same_type),r['last_week'])

    def test_selection_and_test_results(self):
        self.assertEqual(self.winner,'day_type')
        valid = [r for r in self.data['forecasts'] if r['day']<'2012-07-01']
        test = [r for r in self.data['forecasts'] if r['day']>='2012-07-01']
        self.assertEqual((len(valid),len(test)),(4358,4376))
        self.assertEqual(sum(r['fallback'] for r in test),39)
        self.assertEqual(sum(r['actual'] for r in test),1111901)
        def mae(rows,m):
            return mean(abs(r['actual']-r[m]) for r in rows)
        self.assertEqual(min(a.METHODS,key=lambda m:mae(valid,m)),self.winner)
        self.assertAlmostEqual(100*(1-mae(test,self.winner)/mae(test,'last_week')),19.30883,5)
        for r in self.data['scores']:
            rows = valid if r['period']=='validation' else test
            self.assertAlmostEqual(r['mae'],mae(rows,r['method']))
            self.assertAlmostEqual(r['wape'],r['mae']/mean(t['actual'] for t in rows))

    def test_reject_bad_totals(self):
        with (a.BASE/'data'/'hour.csv').open(encoding='utf8',newline='') as f:
            row = next(csv.DictReader(f))
        for changes in [dict(cnt='0'),dict(weekday='9'),dict(hr='25')]:
            with self.assertRaises(ValueError):
                a.validate(row|changes)


if __name__=='__main__':
    unittest.main()
