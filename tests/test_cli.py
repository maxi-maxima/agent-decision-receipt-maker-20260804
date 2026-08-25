import json, subprocess, sys, pathlib, tempfile
root=pathlib.Path(__file__).resolve().parents[1]
sample=root/'examples'/'run.json'
out=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample)], text=True)
data=json.loads(out)
assert data['status']=='ready-for-review'
assert len(data['receipt_sha256'])==64
md=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), '--format','markdown'], text=True)
assert '# Agent Decision Receipt' in md and 'ready-for-review' in md
sarif=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), '--format','sarif'], text=True)
sarif_data=json.loads(sarif)
assert sarif_data['version']=='2.1.0'
assert sarif_data['runs'][0]['invocations'][0]['executionSuccessful'] is True
assert sarif_data['runs'][0]['results']==[]
bundle=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), str(root/'examples'/'risky-run.json')], text=True)
bundle_data=json.loads(bundle)
assert bundle_data['bundle_version']=='1.0'
assert bundle_data['receipt_count']==2
assert bundle_data['status']=='needs-human-review'
assert bundle_data['status_counts']['ready-for-review']==1
assert bundle_data['status_counts']['needs-human-review']==1
bundle_md=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), str(root/'examples'/'risky-run.json'), '--format','markdown'], text=True)
assert '# Agent Decision Receipt Bundle' in bundle_md and 'Receipt 2' in bundle_md
bundle_sarif=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), str(root/'examples'/'risky-run.json'), '--format','sarif'], text=True)
bundle_sarif_data=json.loads(bundle_sarif)
assert bundle_sarif_data['runs'][0]['invocations'][0]['executionSuccessful'] is False
assert {r['ruleId'] for r in bundle_sarif_data['runs'][0]['results']}=={'missing-evidence','missing-verification','risks-without-mitigation'}
with tempfile.NamedTemporaryFile('w', encoding='utf-8', suffix='.json', delete=False) as f:
    json.dump({'goal':'investigate flaky run'}, f)
    missing_path=f.name
try:
    failed_sarif=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), missing_path, '--format','sarif'], text=True)
finally:
    pathlib.Path(missing_path).unlink(missing_ok=True)
failed_data=json.loads(failed_sarif)
assert failed_data['runs'][0]['invocations'][0]['executionSuccessful'] is False
assert {r['ruleId'] for r in failed_data['runs'][0]['results']}=={'missing-evidence','missing-verification'}
print('ok agent-decision-receipt-maker')
