import json, subprocess, sys, pathlib, tempfile
root=pathlib.Path(__file__).resolve().parents[1]
sample=root/'examples'/'run.json'
out=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample)], text=True)
data=json.loads(out)
assert data['status']=='ready-for-review'
assert len(data['receipt_sha256'])==64
md=subprocess.check_output([sys.executable, str(root/'src'/'agent_decision_receipt_maker.py'), str(sample), '--format','markdown'], text=True)
assert '# Agent Decision Receipt' in md and 'ready-for-review' in md
print('ok agent-decision-receipt-maker')
