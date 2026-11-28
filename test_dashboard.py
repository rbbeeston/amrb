import unittest
from dashboard import render_html
import report, neutrality
class DashboardTests(unittest.TestCase):
 def test_partial_and_escape(self):
  m=neutrality.manifest(1,42)
  d=dict(config={'model':'<script>alert(1)</script>','runs':1},fingerprint=neutrality.fingerprint(),manifest=m,rows=[])
  r=report.analyze(d,'neutrality','sample.json',{})
  h=render_html([r]); self.assertIn('&lt;script&gt;',h); self.assertNotIn('<script>alert(1)</script>',h); self.assertEqual(h,render_html([r]))
