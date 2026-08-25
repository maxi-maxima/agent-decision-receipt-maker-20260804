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

def make_bundle(receipts):
    counts={}
    for receipt in receipts:
        counts[receipt['status']]=counts.get(receipt['status'], 0)+1
    payload={
      'bundle_version':'1.0',
      'created_at':datetime.datetime.utcnow().replace(microsecond=0).isoformat()+'Z',
      'receipt_count':len(receipts),
      'status':'ready-for-review' if counts.get('needs-human-review', 0)==0 else 'needs-human-review',
      'status_counts':counts,
      'receipts':receipts}
    canonical=json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    payload['bundle_sha256']=hashlib.sha256(canonical).hexdigest()
    return payload

def make_sarif(payload):
    rules={
      'missing-evidence':'Receipt has no evidence entries.',
      'missing-verification':'Receipt has no verification checks.',
      'risks-without-mitigation':'Receipt lists risks without mitigation.'
    }
    receipts=payload['receipts'] if 'receipts' in payload else [payload]
    results=[]
    for idx, receipt in enumerate(receipts, 1):
        for gap in receipt['gaps']:
            results.append({
              'ruleId':gap,
              'level':'warning',
              'message':{'text':f"Receipt {idx}: {rules.get(gap, gap)}"},
              'properties':{'receipt_sha256':receipt['receipt_sha256']}
            })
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
          'executionSuccessful':payload['status']=='ready-for-review',
          'properties':{'receipt_sha256':payload.get('receipt_sha256'), 'bundle_sha256':payload.get('bundle_sha256')}
        }],
        'results':results
      }]
    }

def print_markdown(payload):
    if 'receipts' not in payload:
      r=payload
      print(f"# Agent Decision Receipt\n\nStatus: **{r['status']}**\n\nGoal: {r['goal']}\n\nHash: `{r['receipt_sha256']}`\n")
      for k in ['actions','evidence','checks','risks','assumptions','gaps']:
        print(f"## {k.title()}\n"+'\n'.join(f'- {x}' for x in r[k])+'\n')
      return
    print(f"# Agent Decision Receipt Bundle\n\nStatus: **{payload['status']}**\n\nReceipts: {payload['receipt_count']}\n\nHash: `{payload['bundle_sha256']}`\n")
    for idx, receipt in enumerate(payload['receipts'], 1):
      print(f"## Receipt {idx}: {receipt['goal']}\n")
      print(f"- Status: {receipt['status']}")
      print(f"- Agent: {receipt['agent']}")
      print(f"- Hash: `{receipt['receipt_sha256']}`")
      print(f"- Gaps: {', '.join(receipt['gaps']) if receipt['gaps'] else 'none'}\n")

def main():
    p=argparse.ArgumentParser(description='Create a reviewable JSON/Markdown/SARIF receipt for an autonomous agent run.')
    p.add_argument('input', nargs='+'); p.add_argument('--format', choices=['json','markdown','sarif'], default='json')
    a=p.parse_args()
    receipts=[make_receipt(load(path)) for path in a.input]
    payload=receipts[0] if len(receipts)==1 else make_bundle(receipts)
    if a.format=='json': print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif a.format=='sarif': print(json.dumps(make_sarif(payload), indent=2, ensure_ascii=False))
    else: print_markdown(payload)
if __name__=='__main__': main()
