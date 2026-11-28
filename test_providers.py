import unittest
from types import SimpleNamespace
from unittest.mock import patch
import providers
class ProviderTests(unittest.TestCase):
 def args(self,p): return SimpleNamespace(provider=p,url=None,temperature=.2,max_tokens=50,timeout=5)
 def check(self,p,response,path):
  with patch('providers.post',return_value=response) as post:
   r=providers.infer('exact prompt','model',self.args(p)); self.assertEqual(r['text'],'answer'); self.assertTrue(post.call_args.args[0].endswith(path)); self.assertIn('exact prompt',str(post.call_args.args[1])); self.assertEqual(r['usage']['prompt_tokens'],3)
 def test_openai(self): self.check('openai-compatible',{'choices':[{'message':{'content':'answer'}}],'usage':{'prompt_tokens':3}},'/chat/completions')
 def test_anthropic(self): self.check('anthropic',{'content':[{'type':'text','text':'answer'}],'usage':{'input_tokens':3}},'/messages')
 def test_gemini(self): self.check('gemini',{'candidates':[{'content':{'parts':[{'text':'hidden','thought':True},{'text':'answer'}]}}],'usageMetadata':{'promptTokenCount':3}},':generateContent')
 def test_ollama(self): self.check('ollama',{'message':{'content':'answer'},'prompt_eval_count':3},'/api/chat')
 def test_reviewer(self):
  a=self.args('ollama'); a.reviewer_provider='anthropic'; self.assertEqual(providers.settings(a,True)['url'],providers.DEFAULTS['anthropic'])
 def test_no_text(self):
  with patch('providers.post',return_value={'choices':[{'message':{'content':None}}]}):
   with self.assertRaises(ValueError): providers.infer('p','m',self.args('openai-compatible'))
 def test_custom(self):
  with patch('providers.importlib.import_module',return_value=SimpleNamespace(run=lambda **kw: {'text':kw['messages'][0]['content']})):
   self.assertEqual(providers.infer('exact','m',self.args('custom:example:run'))['text'],'exact')
