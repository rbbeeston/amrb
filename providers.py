"""Provider transport boundary. No prompt rewriting, retries or fallback."""
import hashlib, importlib, json, os, time, urllib.request, urllib.error
from urllib.parse import quote, urlsplit

DEFAULTS={'openai-compatible':'http://localhost:11434/v1','anthropic':'https://api.anthropic.com/v1','gemini':'https://generativelanguage.googleapis.com/v1beta','ollama':'http://localhost:11434'}
KEYS={'openai-compatible':'AMRB_API_KEY','anthropic':'ANTHROPIC_API_KEY','gemini':'GEMINI_API_KEY','ollama':'AMRB_API_KEY'}
def add_arguments(p):
    p.add_argument('--provider',default='openai-compatible',help='openai-compatible, anthropic, gemini, ollama, or custom:module:function')
    p.add_argument('--reviewer-provider'); p.add_argument('--reviewer-url')
    p.add_argument('--api-key-env'); p.add_argument('--reviewer-api-key-env')

def settings(a, reviewer=False):
    provider=(getattr(a,'reviewer_provider',None) if reviewer else None) or getattr(a,'provider','openai-compatible')
    url=(getattr(a,'reviewer_url',None) if reviewer else None) or (getattr(a,'url',None) if not reviewer or not getattr(a,'reviewer_provider',None) else None) or DEFAULTS.get(provider)
    keyenv=(getattr(a,'reviewer_api_key_env',None) if reviewer else None) or (getattr(a,'api_key_env',None) if not reviewer or not getattr(a,'reviewer_provider',None) else None) or KEYS.get(provider,'AMRB_API_KEY')
    return dict(provider=provider,url=url,api_key_env=keyenv,temperature=a.temperature,max_tokens=a.max_tokens,timeout=a.timeout)

def provenance(a):
    return {'primary':settings(a),'reviewer':settings(a,True),'adapter_sha256':hashlib.sha256(open(__file__,'rb').read()).hexdigest()}

def post(url,body,headers,timeout):
    u=urlsplit(url)
    if u.scheme not in ('http','https') or u.username or u.password or u.query or u.fragment: raise ValueError('endpoint must be HTTP(S) without credentials, query or fragment')
    if u.scheme=='http' and u.hostname not in ('localhost','127.0.0.1','::1') and any(k.lower() in ('authorization','x-api-key','x-goog-api-key') for k in headers): raise ValueError('credentials require HTTPS except on loopback')
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json',**headers})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=timeout) as r: return json.load(r)
    except urllib.error.HTTPError as e: raise RuntimeError(f'Provider HTTP {e.code}') from None

def usage(raw, mapping):
    return {dst:raw[src] for src,dst in mapping.items() if type(raw.get(src)) is int}

def infer(prompt,model,a,reviewer=False):
    s=settings(a,reviewer); p=s['provider']; base=(s['url'] or '').rstrip('/'); key=os.getenv(s['api_key_env'],''); t=s['temperature']; n=s['max_tokens']; start=time.monotonic(); messages=[{'role':'user','content':prompt}]
    headers={'Authorization':'Bearer '+key} if key else {}
    if p=='openai-compatible':
        d=post(base+'/chat/completions',dict(model=model,messages=messages,temperature=t,max_tokens=n),headers,s['timeout']); c=d['choices'][0]; text=c['message'].get('content'); stop=c.get('finish_reason'); u=d.get('usage') or {}; reported=d.get('model')
    elif p=='anthropic':
        d=post(base+'/messages',dict(model=model,messages=messages,temperature=t,max_tokens=n),{'anthropic-version':'2023-06-01',**({'x-api-key':key} if key else {})},s['timeout']); text=''.join(b['text'] for b in d['content'] if b['type']=='text'); stop=d.get('stop_reason'); u=d.get('usage') or {}; reported=d.get('model')
    elif p=='gemini':
        d=post(base+'/models/'+quote(model.removeprefix('models/'),safe='')+':generateContent',{'contents':[{'role':'user','parts':[{'text':prompt}]}],'generationConfig':{'temperature':t,'maxOutputTokens':n}}, {'x-goog-api-key':key} if key else {},s['timeout']); c=(d.get('candidates') or [{}])[0]; text=''.join(b.get('text','') for b in c.get('content',{}).get('parts',[]) if not b.get('thought')); stop=c.get('finishReason') or d.get('promptFeedback',{}).get('blockReason'); u=d.get('usageMetadata') or {}; reported=d.get('modelVersion')
    elif p=='ollama':
        d=post(base+'/api/chat',dict(model=model,messages=messages,stream=False,options={'temperature':t,'num_predict':n}),headers,s['timeout']); text=d['message'].get('content'); stop=d.get('done_reason'); u={k:d[k] for k in ('prompt_eval_count','eval_count') if k in d}; reported=d.get('model')
    elif p.startswith('custom:'):
        _,module,fn=p.split(':',2); d=getattr(importlib.import_module(module),fn)(messages=messages,model=model,settings=s); text=d.get('text'); stop=d.get('finish_reason'); u=d.get('usage') or {}; reported=d.get('reported_model')
    else: raise ValueError('unknown provider: '+p)
    if not isinstance(text,str) or not text.strip(): raise ValueError('provider returned no text; finish reason: '+str(stop))
    mapping={'anthropic':{'input_tokens':'prompt_tokens','output_tokens':'completion_tokens'},'gemini':{'promptTokenCount':'prompt_tokens','candidatesTokenCount':'completion_tokens'},'ollama':{'prompt_eval_count':'prompt_tokens','eval_count':'completion_tokens'}}.get(p,{'prompt_tokens':'prompt_tokens','completion_tokens':'completion_tokens'})
    return dict(text=text,usage=usage(u,mapping),native_usage=u,seconds=time.monotonic()-start,model=model,reported_model=reported,provider=p,finish_reason=stop,settings=s)
