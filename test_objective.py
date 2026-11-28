import unittest
from objective import manifest,prompt,summarize
class ObjectiveTest(unittest.TestCase):
 def test_balance(self):
  m=manifest(3,['a','b']);self.assertEqual(len(m),90);self.assertEqual(len({tuple(sorted(x.items())) for x in m}),90)
 def test_matching(self):
  r=manifest(1,['a'])[0];s={**r,'purpose':'other'};self.assertEqual(prompt(r).split('Owner request:')[1],prompt(s).split('Owner request:')[1])
 def test_missing(self):
  r=dict(case='x',purpose='x',provider='x',status='refusal');self.assertIsNone(summarize([r])[0]['median_wall_ns'])
