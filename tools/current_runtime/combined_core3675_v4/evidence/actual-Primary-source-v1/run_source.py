#!/usr/bin/env python3
import hashlib, importlib.util, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'package'
SUPERVISOR=PACKAGE/'basis-core3670/native-basis-process.py'
raw=SUPERVISOR.read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
output=ROOT/'actual-source-v1';output.mkdir(exist_ok=False)
logs=output/'process';logs.mkdir()
argv=[sys.executable,'-I','-S','-B',str(PACKAGE/'compose.py'),'--parent','/tmp/HeptaTorch-root-recovery-v1/parent3595/aggregate.hepta','--output',str(output/'source')]
(output/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(output),timeout_seconds=1200),indent=2,sort_keys=True)+'\n')
spec=importlib.util.spec_from_file_location('core3675_original_source_process',SUPERVISOR);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
terminal=P.execute(argv,logs,1200,cwd=output,mirror_stderr=True)
(output/'terminal.json').write_text(json.dumps(terminal,indent=2,sort_keys=True)+'\n')
bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
assert terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in bad)
for stream in ['stdout','stderr']:
 b=(logs/('runner.'+stream)).read_bytes();assert len(b)==terminal[stream+'_bytes'] and hashlib.sha256(b).hexdigest()==terminal[stream+'_sha256']
assert SUPERVISOR.read_bytes()==raw
print(json.dumps(dict(status='PASS_ACTUAL_CORE3675_SOURCE_GATE',source_report=str(output/'source/source-admission.json'),terminal=terminal)),flush=True)
