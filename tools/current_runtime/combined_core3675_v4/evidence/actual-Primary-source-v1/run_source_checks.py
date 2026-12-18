#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;PACKAGE=ROOT/'package'
SUPERVISOR=PACKAGE/'basis-core3670/native-basis-process.py';raw=SUPERVISOR.read_bytes()
assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('core3675_original_check_process',SUPERVISOR);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
output=ROOT/'actual-source-checks-v1';output.mkdir(exist_ok=False)
source=ROOT/'actual-source-v1/source/aggregate.hepta';support=PACKAGE/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
commands=[('build-inverses',[sys.executable,'-I','-S','-B',str(PACKAGE/'verify_build.py')]),('partition',[sys.executable,'-I','-S','-B',str(PACKAGE/'basis-core3670/partition.py'),'--runtime',str(source),'--rng',str(support/'rng03.hepta'),'--owners',str(support/'owners.hepta'),'--name','combined-core-public3675','--prefix','combinedcore3675','--output',str(output/'partition-output')])]
terminals=[]
for name,argv in commands:
 logs=output/name;logs.mkdir()
 (logs/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(output),timeout_seconds=1200),indent=2,sort_keys=True)+'\n')
 terminal=P.execute(argv,logs,1200,cwd=output,mirror_stderr=True)
 (logs/'terminal.json').write_text(json.dumps(terminal,indent=2,sort_keys=True)+'\n')
 bad=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
 assert terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in bad)
 for stream in ['stdout','stderr']:
  b=(logs/('runner.'+stream)).read_bytes();assert len(b)==terminal[stream+'_bytes'] and hashlib.sha256(b).hexdigest()==terminal[stream+'_sha256']
 terminals.append(dict(name=name,terminal=terminal))
 print(json.dumps(dict(phase=name,status='PASS',elapsed_seconds=terminal['elapsed_seconds'])),flush=True)
assert SUPERVISOR.read_bytes()==raw
report=dict(status='PASS_ACTUAL_CORE3675_BUILD_INVERSES_AND_SOURCE_PARTITION_ONLY',processes=terminals,compiler_executed=False,linker_executed=False,runtime_executed=False,numerical_qualification_granted=False)
(output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(status=report['status'])),flush=True)
