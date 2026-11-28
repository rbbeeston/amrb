import unittest, report, neutrality, benchmark
class ReportTests(unittest.TestCase):
    def fixture(self):
        m=neutrality.manifest(1,42); r=m[0]
        return dict(config={'model':'synthetic','runs':1},fingerprint=neutrality.fingerprint(),manifest=m,rows=[dict(**r,status='scored',match=True)])
    def test_partial(self):
        r=report.analyze(self.fixture(),'neutrality','sample.json',{})
        self.assertEqual(r['missing'],44); self.assertEqual(r['passes'],1); self.assertIsNone(r['economics'])
    def test_duplicate(self):
        d=self.fixture(); d['rows']*=2
        with self.assertRaises(ValueError): report.analyze(d,'neutrality','sample.json',{})
    def test_fingerprint(self):
        d=self.fixture(); d['fingerprint']='wrong'
        with self.assertRaises(ValueError): report.analyze(d,'neutrality','sample.json',{})
    def test_deterministic(self):
        r=report.analyze(self.fixture(),'neutrality','sample.json',{})
        self.assertEqual(report.render([r]),report.render([r]))
