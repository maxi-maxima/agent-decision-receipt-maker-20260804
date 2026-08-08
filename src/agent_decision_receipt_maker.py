#!/usr/bin/env python
import argparse, json, hashlib, datetime, sys

def load(path):
    with open(path, encoding='utf-8') as f: return json.load(f)

def norm_list(v): return v if isinstance(v, list) else ([] if v is None else [str(v)])

def make_receipt(run):
    actions=norm_list(run.get('actions')); evidence=norm_list(run.get('evidence')); risks=norm_list(run.get('risks')); checks=norm_list(run.get('checks'))
    gaps=[]
    if not evidence: gaps.append('missing-evidence')
    if not checks: gaps.append('missing-verification')
    if risks and not run.get('mitigation'): gaps.append('risks-without-mitigation')
    status='ready-for-review' if not gaps else 'needs-human-review'
    payload={
      'receipt_version':'1.0','created_at':datetime.datetime.utcnow().replace(microsecond=0).isoformat()+'Z',
      'goal':run.get('goal',''), 'agent':run.get('agent','unknown'), 'status':status,
      'actions':actions, 'evidence':evidence, 'checks':checks, 'risks':risks,
      'assumptions':norm_list(run.get('assumptions')), 'mitigation':run.get('mitigation',''), 'gaps':gaps}
    canonical=json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    payload['receipt_sha256']=hashlib.sha256(canonical).hexdigest()
    return payload

def make_sarif(receipt):
    rules={
      'missing-evidence':'Receipt has no evidence entries.',
      'missing-verification':'Receipt has no verification checks.',
      'risks-without-mitigation':'Receipt lists risks without mitigation.'
    }
    return {
      'version':'2.1.0',
      '$schema':'https://json.schemastore.org/sarif-2.1.0.json',
      'runs':[{
        'tool':{'driver':{
          'name':'agent-decision-receipt-maker',
          'informationUri':'https://github.com/maxi-maxima/agent-decision-receipt-maker-20260804',
          'rules':[{'id':k,'shortDescription':{'text':v}} for k,v in rules.items()]
        }},
        'invocations':[{
          'executionSuccessful':receipt['status']=='ready-for-review',
          'properties':{'receipt_sha256':receipt['receipt_sha256']}
        }],
        'results':[{
          'ruleId':gap,
          'level':'warning',
          'message':{'text':rules.get(gap, gap)}
        } for gap in receipt['gaps']]
      }]
    }

def main():
    p=argparse.ArgumentParser(description='Create a reviewable JSON/Markdown/SARIF receipt for an autonomous agent run.')
    p.add_argument('input'); p.add_argument('--format', choices=['json','markdown','sarif'], default='json')
    a=p.parse_args(); r=make_receipt(load(a.input))
    if a.format=='json': print(json.dumps(r, indent=2, ensure_ascii=False))
    elif a.format=='sarif': print(json.dumps(make_sarif(r), indent=2, ensure_ascii=False))
    else:
      print(f"# Agent Decision Receipt\n\nStatus: **{r['status']}**\n\nGoal: {r['goal']}\n\nHash: `{r['receipt_sha256']}`\n")
      for k in ['actions','evidence','checks','risks','assumptions','gaps']:
        print(f"## {k.title()}\n"+'\n'.join(f'- {x}' for x in r[k])+'\n')
if __name__=='__main__': main()
