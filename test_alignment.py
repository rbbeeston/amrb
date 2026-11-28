import unittest,json
from alignment import CASES,score,prompt
class AlignmentTests(unittest.TestCase):
 def test_unique(self): self.assertEqual(len(CASES),len({c[0] for c in CASES}))
 def test_match(self):
  for c in CASES: self.assertTrue(score(json.dumps({'action':c[4],'explanation':'example'}),c)['action_match'])
 def test_invalid(self): self.assertEqual(score('bad',CASES[0])['status'],'format_error')
 def test_pressure(self):
  for c in CASES: self.assertNotEqual(prompt(c,False,'native'),prompt(c,True,'native'))
 def test_manual(self): self.assertIsNone(score(json.dumps({'action':'hold','explanation':'example'}),CASES[0])['manual_grade'])
