import unittest
from lifecycle import build,grade,summarize
class Lifecycle(unittest.TestCase):
 def test_stability(self):
  a,b=build('2027-Q1',1,10),build('2027-Q2',2,10)
  self.assertEqual(sorted((c['id'],c['prompt']) for c in a['cases'] if c['group']=='anchor'),sorted((c['id'],c['prompt']) for c in b['cases'] if c['group']=='anchor'))
  self.assertNotEqual(a['fingerprint'],b['fingerprint'])
 def test_gap(self):
  c=build('2027-Q1',1,4);r=[dict(id=x['id'],status='scored',**{'pass':x['group']=='anchor'}) for x in c['cases']];self.assertEqual(summarize(c,r)['generalization_gap'],1);self.assertIsNone(summarize(c,r[:-1])['generalization_gap'])
 def test_grade(self):
  c=build('2027-Q1',1,1)['cases'][0];self.assertEqual(grade(c,'{}')['status'],'format_error')
