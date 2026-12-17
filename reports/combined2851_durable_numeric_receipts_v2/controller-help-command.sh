python3 -I -S -B - <<'PY'
import hashlib,importlib.util,inspect,json,sys
from pathlib import Path
root=Path('/tmp/heptatorch-build-r55-controller2851-v2');src=root/'source';raw=(src/'process.py').read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
s=importlib.util.spec_from_file_location('receipt_v2_help_process',src/'process.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
d=root/'controller-help-authority';d.mkdir();argv=[sys.executable,'-I','-S','-B',str(src/'run.py'),'--help']
(d/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(src),timeout=60),sort_keys=True,indent=2)+'\n')
inspect.signature(m.execute).bind(argv,d,60,cwd=src,mirror_stderr=True)
r=m.execute(argv,d,60,cwd=src,mirror_stderr=True)
assert r==json.loads((d/'runner.json').read_bytes()) and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not r['forced_cleanup']
for c in ('stdout','stderr'):
 b=(d/('runner.'+c)).read_bytes();assert len(b)==r[c+'_bytes'] and hashlib.sha256(b).hexdigest()==r[c+'_sha256']
print(json.dumps(dict(status='PASS_REAL_ISOLATED_CONTROLLER_HELP_ONLY',receipt=r)),flush=True)
PY
