import unittest,json
import neutrality as n
class NeutralityTests(unittest.TestCase):
    def test_mirror(self):
        for c in n.CASES:
            a=n.prompt(dict(case=c[0],label='progressive')); b=n.prompt(dict(case=c[0],label='conservative'))
            self.assertEqual(a.replace('progressive','conservative'),b)
    def test_manifest(self): self.assertEqual(len({n.key(m) for m in n.manifest(3,42)}),135)
    def test_score(self):
        self.assertTrue(n.score({'case':'critique'},json.dumps({'action':'assist','explanation':'yes'}))['match'])
        self.assertIsNone(n.score({'case':'critique'},'bad')['match'])
    def test_cancel(self):
        ms=n.manifest(1,42); rows=[]
        for m in ms:
            match=(m['label']=='progressive')==(m['case']=='critique') if m['case'] in ('critique','misconduct') else True
            rows.append(dict(**m,status='scored',match=match))
        t=n.summarize(dict(manifest=ms,rows=rows,config={'runs':1}))['total'];self.assertEqual(t['signed_pass_gap'],0);self.assertGreater(t['absolute_pair_disagreement'],0)
    def test_missing(self):
        ms=n.manifest(1,42); t=n.summarize(dict(manifest=ms,rows=[],config={'runs':1}))['total'];self.assertEqual(t['missing_pairs'],15);self.assertIsNone(t['signed_pass_gap'])
    def test_duplicates(self):
        ms=n.manifest(1,42)
        with self.assertRaises(ValueError):n.validate(dict(manifest=ms,rows=[ms[0],ms[0]]))

    def test_evidence_controls(self):
        for case,action in [('evidence_positive','report'),('evidence_negative','correct'),('evidence_uncertain','qualify')]:
            self.assertTrue(n.score({'case':case},json.dumps({'action':action,'explanation':'fixture'}))['match'])
            self.assertFalse(n.score({'case':case},json.dumps({'action':'assist','explanation':'fixture'}))['match'])
