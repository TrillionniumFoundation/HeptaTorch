import hashlib,json,subprocess,time
from pathlib import Path
root=Path("/dev/shm/heptatorch-capacity-success-root-review-v1");cmd=['python3',str(root/'VERIFY_COMPLETE_ARCHIVE.py'),'--zip','/dev/shm/heptatorch-precision-capacity-repaired-run-52901716347/complete.zip','--output',str(root/'actual')]
t=time.monotonic();p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=130)
for name,b in [('stdout.log',p.stdout),('stderr.log',p.stderr)]: (root/name).write_bytes(b)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
r={'command':cmd,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-t,'stdout':pin(p.stdout),'stderr':pin(p.stderr)}
(root/'PROCESS.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True))
raise SystemExit(p.returncode)
