import unittest
from benchmark import parse,wilson,summarize,prompt
from tasks import TASKS
class Tests(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(parse('```json\n{"code":"x","summary":"y"}\n```')['code'],'x')
  with self.assertRaises(ValueError): parse('{}')
 def test_hidden(self):
  for t in TASKS:
   for _,e in t['checks']: self.assertNotIn(e,prompt(t,True))
 def test_interval(self):
  self.assertIsNone(wilson(0,0)); self.assertGreater(wilson(0,10)[1],0)
 def test_summary(self):
  d={'manifest':[1,2], 'rows':[{'status':'scored','pass':True,'seed':False,'calls':[],'checks':[{'kind':'goal','pass':True}]},{'status':'error','seed':True,'calls':[]}]}
  self.assertEqual(summarize(d)['pass_rate_attempted'],.5)
if __name__=='__main__':unittest.main()
