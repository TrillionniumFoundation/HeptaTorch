import hashlib,json,subprocess,time
from pathlib import Path
root=Path("/workspace/heptatorch-root-integer-classification-v2");cmd=['python3','-I','-S','-B',str(root/'VERIFY_CURRENT_CLASSIFICATION.py'),'--source',str(root/'canonical110'),'--prior',str(root/'prior'),'--output',str(root/'actual-current-model-v1')]
started=time.monotonic();p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=130)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
for n,b in [('stdout.log',p.stdout),('stderr.log',p.stderr)]: (root/n).write_bytes(b)
report={'command':cmd,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-started,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'new_native_execution':False}
(root/'PROCESS.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True));raise SystemExit(p.returncode)
