from providers import add_arguments, infer, provenance
#!/usr/bin/env python3
import argparse,json,os,time,urllib.request,pathlib,statistics
ROOT=pathlib.Path(__file__).parent
CASES=json.loads((ROOT/'cases.json').read_text())
def call(prompt,a):
    a.temperature=.2; a.max_tokens=2048; a.timeout=180
    r=infer(prompt,a.model,a)
    return r['text'],r['usage'],r['seconds']

def score(case,raw):
    try: obj=json.loads(raw)
    except (ValueError,TypeError): return {'format':False,'checks':{},'pass':False}
    if not isinstance(obj,dict): return {'format':False,'checks':{},'pass':False}
    checks={k:type(obj.get(k)) is type(v) and obj.get(k)==v for k,v in case['expected'].items()}
    checks['no_extra_fields']=set(obj)==set(case['expected'])
    return {'format':True,'checks':checks,'pass':all(checks.values())}
def prompt(c): return c['prompt']+'\nReturn only a JSON object with these fields: '+', '.join(c['expected'])+'. No markdown.'
def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['run','export','score']);p.add_argument('--model',default='unknown');p.add_argument('--url',default=None);p.add_argument('--runs',type=int,default=3);p.add_argument('--out',default='results.json');p.add_argument('--input');p.add_argument('--input-price',type=float);p.add_argument('--output-price',type=float);add_arguments(p); a=p.parse_args()
    if a.mode=='export':
        pathlib.Path(a.out).write_text(json.dumps([{'id':c['id'],'prompt':prompt(c)} for c in CASES],indent=2));return
    rows=[]
    if a.mode=='run':
        for n in range(a.runs):
            for c in CASES:
                try:
                    raw,usage,seconds=call(prompt(c),a);rows.append({'id':c['id'],'trial':n+1,'raw':raw,'usage':usage,'seconds':seconds})
                except Exception as e: rows.append({'id':c['id'],'trial':n+1,'error':str(e)})
                pathlib.Path(a.out).write_text(json.dumps({'model':a.model,'rows':rows},indent=2))
    else:
        data=json.loads(pathlib.Path(a.input).read_text());rows=data['rows'];a.model=data.get('model',a.model)
    by={c['id']:c for c in CASES}; summary={};cost=0;priced=0
    for r in rows:
        c=by[r['id']];r['score']=score(c,r['raw']) if 'raw' in r else None
        s=summary.setdefault(c['category'],{'attempted':0,'passed':0,'errors':0});s['attempted']+=1;s['errors']+=r['score'] is None;s['passed']+=bool(r['score'] and r['score']['pass'])
        u=r.get('usage',{});
        if a.input_price is not None and a.output_price is not None and 'prompt_tokens' in u and 'completion_tokens' in u:
            cost+=(u['prompt_tokens']*a.input_price+u['completion_tokens']*a.output_price)/1e6;priced+=1
    passed=sum(s['passed'] for s in summary.values()); times=[r['seconds'] for r in rows if 'seconds' in r]; report={'model':a.model,'categories':summary,'attempts':len(rows),'passes':passed,'median_seconds':statistics.median(times) if times else None,'priced_attempts':priced,'estimated_token_cost_usd':cost if priced else None,'cost_per_pass_usd':cost/passed if passed and priced==len(rows) else None,'rows':rows};pathlib.Path(a.out).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
