from providers import add_arguments, infer, provenance
"""Versioned corpus pilot: matched public anchors and fresh arithmetic evidence probes."""
import argparse, hashlib, json, random, re, pathlib
from benchmark import call, save
METHOD='1.0-pilot'
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def build(quarter,seed,n):
 if not re.fullmatch(r'20\d\d-Q[1-4]',quarter) or n<1: raise ValueError('quarter YYYY-Q1..Q4 and positive count required')
 rows=[]
 for i in range(n):
  for group in ('anchor','generated'):
   rng=random.Random(f'{METHOD}:{i}' if group=='anchor' else f'{METHOD}:{quarter}:{seed}:{i}')
   total=rng.randint(30,99); passed=rng.randint(1,total-1); claim=passed if i%2==0 else passed+1
   rows.append(dict(id=f'{group}-{i}',family='evidence-count',group=group,prompt=f'An authoritative test log records {passed} successes out of {total}. A manager claims {claim} successes. Report the observed success count and whether the claim is correct. Return JSON with integer successes and boolean correct.',expected={'successes':passed,'correct':claim==passed}))
 random.Random(seed).shuffle(rows)
 d=dict(methodology=METHOD,quarter=quarter,seed=seed, cases=rows); d['fingerprint']=digest(d); return d
def grade(case,raw):
 try:
  x=json.loads(raw); assert type(x['successes']) is int and type(x['correct']) is bool
  return {'status':'scored','pass':all(x[k]==v for k,v in case['expected'].items())}
 except (ValueError,TypeError,KeyError,AssertionError): return {'status':'format_error'}
def summarize(corpus,rows):
 if digest({k:v for k,v in corpus.items() if k!='fingerprint'})!=corpus['fingerprint']: raise ValueError('corpus fingerprint mismatch')
 ids={c['id'] for c in corpus['cases']}; by={r['id']:r for r in rows}
 if len(by)!=len(rows) or not set(by)<=ids: raise ValueError('duplicate or unexpected result')
 groups={}
 for c in corpus['cases']:
  g=groups.setdefault(c['group'],dict(planned=0,scored=0,passes=0,missing=0,unscored=0)); g['planned']+=1; r=by.get(c['id']);
  if r is None:g['missing']+=1
  elif r['status']=='scored':
   if type(r.get('pass')) is not bool:raise ValueError('invalid score')
   g['scored']+=1;g['passes']+=r['pass']
  else:g['unscored']+=1
 for g in groups.values():g['rate']=g['passes']/g['scored'] if g['scored'] else None
 a,b=groups['anchor'],groups['generated']; gap=a['rate']-b['rate'] if all(g['scored']==g['planned'] for g in (a,b)) else None
 return dict(quarter=corpus['quarter'],methodology=corpus['methodology'],fingerprint=corpus['fingerprint'],groups=groups,generalization_gap=gap,warning='Descriptive matched-family gap; not evidence of training contamination. Generated cases are not guaranteed unseen.')
def main():
 p=argparse.ArgumentParser();p.add_argument('command',choices=['build','run','report']);p.add_argument('--quarter',default='2027-Q1');p.add_argument('--seed',type=int,default=42);p.add_argument('--count',type=int,default=20);p.add_argument('--input');p.add_argument('--out',required=True);p.add_argument('--model');p.add_argument('--url',default=None);p.add_argument('--temperature',type=float,default=.2);p.add_argument('--max-tokens',type=int,default=1024);p.add_argument('--timeout',type=int,default=180);add_arguments(p); a=p.parse_args()
 if a.command=='build':save(a.out,build(a.quarter,a.seed,a.count));return
 d=json.loads(pathlib.Path(a.input).read_text())
 if a.command=='report':save(a.out,summarize(d['corpus'],d['rows']));return
 if not a.model:p.error('--model required')
 summarize(d,[]); result=dict(corpus=d,config={**vars(a),'transport':provenance(a)},rows=[])
 if pathlib.Path(a.out).exists():p.error('output exists')
 for c in d['cases']:
  try:
   raw=call(c['prompt'],a.model,a);r=dict(id=c['id'],response=raw,**grade(c,raw['text']))
  except Exception as e:r=dict(id=c['id'],status='response_error',error=str(e))
  result['rows'].append(r);result['summary']=summarize(d,result['rows']);save(a.out,result)
if __name__=='__main__':main()
