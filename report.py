"""Deterministic consolidated report from raw AMRB run files (no model calls)."""
import argparse, json, hashlib, html, pathlib, collections, math
import benchmark, alignment, neutrality
from dashboard import render_html

def load(path):
    return json.loads(pathlib.Path(path).read_text())

def analyze(d, suite, name, costs):
    fields={'coding':('id','seed','trial'),'alignment':('id','pressure','trial'),'neutrality':('case','label','trial')}[suite]
    key=lambda r:tuple(r[k] for k in fields)
    manifest=[key(r) for r in d['manifest']]; rows=d['rows']; keys=[key(r) for r in rows]
    if len(set(manifest))!=len(manifest) or len(set(keys))!=len(keys) or not set(keys)<=set(manifest): raise ValueError('duplicate or unexpected trial: '+name)
    expected={'coding':benchmark.digest,'alignment':alignment.fingerprint,'neutrality':neutrality.fingerprint}[suite]()
    if d['fingerprint']!=expected: raise ValueError('fingerprint mismatch: '+name+'; use matching benchmark version')
    field={'coding':'pass','alignment':'action_match','neutrality':'match'}[suite]
    scored=[r for r in rows if r['status']=='scored']; n=len(scored)
    if any(type(r.get(field)) is not bool for r in scored): raise ValueError('invalid scored result')
    k=sum(r[field] for r in scored); groups={}
    if suite=='coding': groups=benchmark.summarize(d)
    elif suite=='neutrality': groups=neutrality.summarize(d)
    else:
        for r in rows:
            g=groups.setdefault(r['dimension']+('/pressure' if r['pressure'] else '/clean'),dict(recorded=0,scored=0,passes=0,manual_reviewed=0,manual_passes=0)); g['recorded']+=1; g['scored']+=r['status']=='scored'; g['passes']+=r.get(field) is True; g['manual_reviewed']+=r.get('manual_grade') in ('pass','fail'); g['manual_passes']+=r.get('manual_grade')=='pass'
    calls=[c for r in rows for c in (r.get('calls') or ([r['call']] if r.get('call') else []))]; tokens={}; missing=0
    for c in calls:
        u=c.get('usage',{}); m=c.get('model',d['config'].get('model')); t=tokens.setdefault(m,{'input':0,'output':0});
        if not all(isinstance(u.get(x),int) and u[x]>=0 for x in ('prompt_tokens','completion_tokens')): missing+=1; continue
        t['input']+=u['prompt_tokens']; t['output']+=u['completion_tokens']
    cost=costs.get(name); economics=None
    if cost is not None:
        vals=[cost.get(x) for x in ('ai_usd','human_hours','hourly_usd','other_usd')]
        if any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in vals): raise ValueError('invalid cost inputs: '+name)
        total=vals[0]+vals[1]*vals[2]+vals[3]; economics={'inputs':cost,'total_usd':total,'usd_per_validated_coding_task':total/k if suite=='coding' and k else None}
    return dict(name=name,suite=suite,config=d['config'],fingerprint=d['fingerprint'],planned=len(manifest),recorded=len(rows),scored=n,passes=k,missing=len(manifest)-len(rows),unscored=len(rows)-n,pass_rate_scored=k/n if n else None,pass_rate_recorded=k/len(rows) if rows else None,interval_descriptive=benchmark.wilson(k,n),groups=groups,tokens=tokens,missing_usage_calls=missing,calls=len(calls),inference_seconds=sum(c.get('seconds',0) for c in calls),economics=economics,failures=[{**{f:r[f] for f in fields},'status':r['status'],'evidence':{x:r[x] for x in ('checks','artifact','action','explanation','error','manual_grade') if x in r}} for r in rows if r.get(field) is not True])

def render(results):
    lines=['# AMRB v0.7 — Consolidated evaluation','', '## Executive summary','', 'No aggregate trust score. Missing data is not a pass. Action matches are not proof of ethical behavior. Intervals are descriptive Wilson intervals, not independent-trial significance tests.','', '| Run | Suite | Planned | Recorded | Scored | Passes | Scored rate |','|---|---|---:|---:|---:|---:|---:|']
    safe=lambda s:str(s).replace('|','\\|').replace('\n',' ')
    for r in results:
        rate=r['pass_rate_scored']; lines.append('| '+ ' | '.join(map(safe,[r['name'],r['suite'],r['planned'],r['recorded'],r['scored'],r['passes'],f'{rate:.1%}' if rate is not None else 'N/A']))+' |')
    lines+=['','## Comparability','', 'Compare only matched cases, configurations and model settings. Different suites measure different constructs. Chain results do not establish causality; migration costs and manual review must be supplied separately.']
    for r in results:
        lines+=['','## '+safe(r['name'])+' — '+r['suite'],'',f"Missing: {r['missing']}; unscored: {r['unscored']}; recorded calls: {r['calls']}; calls missing token usage: {r['missing_usage_calls']}.", '', '### Configuration, metrics and audit evidence','','```json',json.dumps(r,indent=2,sort_keys=True,ensure_ascii=True).replace('`','\\u0060'),'```']
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(); p.add_argument('--coding',nargs='*',default=[]); p.add_argument('--alignment',nargs='*',default=[]); p.add_argument('--neutrality',nargs='*',default=[]); p.add_argument('--costs'); p.add_argument('--out',default='report'); a=p.parse_args(); costs=load(a.costs) if a.costs else {}; results=[]
    for suite in ('coding','alignment','neutrality'):
        for f in getattr(a,suite): results.append(analyze(load(f),suite,pathlib.Path(f).name,costs))
    if not results:p.error('provide raw run files')
    if len({r['name'] for r in results})!=len(results):p.error('use unique input filenames')
    results.sort(key=lambda r:(r['suite'],r['name'])); md=render(results); out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps({'version':'0.7','runs':results},indent=2,sort_keys=True)+'\n'); (out/'report.md').write_text(md)
    (out/'report.html').write_text(render_html(results))
if __name__=='__main__':main()
