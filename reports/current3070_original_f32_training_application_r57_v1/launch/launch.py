#!/usr/bin/env python3
import importlib.util,inspect,json,sys
from pathlib import Path
R=Path("/tmp/heptatorch-build-r57-current3070-f32-application-v1")
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
s=importlib.util.spec_from_file_location('original9586',R/'source/process.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
argv=[sys.executable,'-I','-S','-B',str(R/'source/run.py'),'--paired','/tmp/heptatorch-root-current3070-tanh-v1/paired','--source-index-sha256',"ccf5b58c214ced73e596718bf11f19cdb84366725d8652969839968d89910093",'--output',str(R/'actual-v1')]
auth=R/'controller-authority-v1';auth.mkdir(exist_ok=False)
intent=dict(argv=argv,cwd=str(R/'source'),timeout_seconds=1800)
with (auth/'request-intent.json').open('x') as f:f.write(json.dumps(intent,sort_keys=True,indent=2)+'\n')
inspect.signature(P.execute).bind(argv,auth,1800,cwd=R/'source',mirror_stderr=True)
r=P.execute(argv,auth,1800,cwd=R/'source',mirror_stderr=True)
print(json.dumps(dict(exit_code=r['exit_code'],pid=r.get('pid'),stdout_bytes=r['stdout_bytes'],stderr_bytes=r['stderr_bytes'],stdout_EOF=r['stdout_EOF'],stderr_EOF=r['stderr_EOF'],receipt=str(auth/'runner.json')),sort_keys=True),flush=True)
raise SystemExit(r['exit_code'] if isinstance(r['exit_code'],int) and r['exit_code']>=0 else 1)
