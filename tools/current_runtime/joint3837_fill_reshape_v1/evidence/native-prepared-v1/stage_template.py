#!/usr/bin/env python3
from pathlib import Path
import base64,hashlib,importlib.util,json,os,sys
ROOT=Path(HROOT_VALUE)
FILES=FILES_VALUE
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o022);ROOT.mkdir(exist_ok=False);package=ROOT/'package';package.mkdir()
for row in FILES:
 raw=base64.b64decode(row['base64'],validate=True);assert pin(raw)=={k:row[k]for k in('bytes','sha256')}
 p=package/row['path']
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644);assert p.read_bytes()==raw
assert {p.name for p in package.iterdir()}=={r['path']for r in FILES}
process=package/'basis-process.py';assert pin(process.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
spec=importlib.util.spec_from_file_location('joint3837_original_source_phase_supervisor',process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
source=Path('/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source')
projection=Path('/tmp/HeptaTorch-joint3837-projection-preparation-H-v1/actual')
base=Path('/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis')
canonical=Path('/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository/tools/current_runtime/source/runtime.hepta')
control=ROOT/'source-check-control';control.mkdir()
argv=[sys.executable,'-I','-S','-B',str(package/'source_check.py'),'--source-proof',str(source/'source-admission.json'),'--preflight',str(projection/'actual-preflight/preflight/report.json'),'--supervised-preflight',str(projection/'actual-preflight/report.json'),'--output',str(ROOT/'source-check.json')]
terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False)
bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in bad)
print(json.dumps(dict(status='PASS_CLOSED_SOURCE_AND_ORIGINAL_CONTROLLER_INVERSES',source_check=pin((ROOT/'source-check.json').read_bytes()),terminal=terminal),sort_keys=True),flush=True)
args=[sys.executable,'-I','-S','-B',str(package/'guard.py'),'--source-root',str(source),'--source-package','/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/package','--base',str(base),'--preflight',str(projection/'actual-preflight/preflight/report.json'),'--output',str(ROOT/'native-sampled-v1'),'--compiler',str(base/'inputs/toolchain/stack-module-compiler'),'--linker',str(base/'inputs/toolchain/stack-linker-session'),'--projection-package',str(projection/'projection-package'),'--canonical-source',str(canonical)]
with (ROOT/'actual-guard-argv.json').open('x')as f:f.write(json.dumps(dict(argv=args,original_phase_seconds=1200,original_supervisor_seconds=3600,source_files=len(FILES)),sort_keys=True,indent=2)+'\n')
os.execv(sys.executable,args)
