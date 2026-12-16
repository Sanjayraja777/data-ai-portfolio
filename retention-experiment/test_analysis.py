import csv
import statistics
import unittest
import analyze as a
import prepare


class RetentionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = a.build()
        with prepare.SNAPSHOT.open(encoding='utf8', newline='') as f:
            cls.rows = list(csv.DictReader(f))

    def test_denominators_and_counts(self):
        rows = self.data['arms']
        self.assertEqual([(r['assigned'],r['returned_d1'],r['returned_d7']) for r in rows],
                         [(44700,20034,8502),(45489,20119,8279)])
        for r in rows:
            self.assertEqual(r['returned_both']+r['only_d7'], r['returned_d7'])
            self.assertGreater(r['only_d7'],0)

    def test_weighted_rounds(self):
        for arm in self.data['engagement']:
            observations = [int(r['rounds']) for r in self.rows if r['arm']==arm['arm']
                            for _ in range(int(r['players']))]
            self.assertEqual(statistics.median(observations),arm['median_rounds'])
            self.assertAlmostEqual(statistics.mean(observations),arm['mean_rounds'])
            observations.remove(max(observations))
            self.assertAlmostEqual(statistics.mean(observations),arm['mean_drop_one_max'])

    def test_effect_direction_and_uncertainty(self):
        d7, d1 = self.data['effects']
        self.assertAlmostEqual(d7['diff_pp'],100*(8279/45489-8502/44700))
        self.assertAlmostEqual(d7['p_two_sided'],.00155425,7)
        self.assertAlmostEqual(d7['upper_pp'],-.31210,5)
        self.assertLess(d1['lower_pp'],0)
        self.assertGreater(d1['upper_pp'],0)
        flipped = a.compare(*self.data['arms'][::-1],'returned_d7')
        self.assertAlmostEqual(flipped['upper_pp'],-d7['lower_pp'])

    def test_split_assumption(self):
        equal, alternative, _ = self.data['allocation']
        self.assertAlmostEqual(equal['p_value'],.00860799,7)
        self.assertGreater(alternative['p_value'],.5)
        self.assertEqual(a.sample_split(100,100)['p_value'],1)

    def test_raw_row_checks(self):
        row = dict(userid='1',version='gate_30',retention_1='False',retention_7='True',
                   sum_gamerounds='3')
        with self.assertRaises(ValueError):
            prepare.group_rows([row,row])
        for bad in [dict(retention_1=''),dict(version='other'),dict(sum_gamerounds='-1')]:
            with self.assertRaises(ValueError):
                prepare.group_rows([row|bad])


if __name__=='__main__':
    unittest.main()
