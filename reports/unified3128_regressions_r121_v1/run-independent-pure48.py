#!/usr/bin/env python3
"""New zero-native replay; never changes historical outer session 72843 UNKNOWN."""
from pathlib import Path
import gc,hashlib,importlib.util,json,sys
W=Path('/workspace/scratch/26f138161a0c')
R=Path('/dev/shm/heptatorch-root-unified3128-regressions-r119-v1')
OBS=R/'observer48';PROJECT=R/'project48';OLD=R/'original48'
BUILD=Path('/tmp/heptatorch-root-unified3128-r117-v1/paired/native-first')
RUN=Path('/tmp/heptatorch-root-original3128-pure-recovery-r121-v1')
A=W/'unified3128-r121-recovered-pure-results'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):
    with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
restore=W/'r120-control/original48-physical-restore-r121.json'
restored=json.loads(restore.read_bytes())
for row in restored['rows']:
    p=Path(row['path']);assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
proc=PROJECT/'tests/current_runtime_process.py'
assert pin(proc.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
spec=importlib.util.spec_from_file_location('original48_recovery_r121_supervisor',proc);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
RUN.mkdir(exist_ok=False);A.mkdir(exist_ok=False)
def phase(name,script,args,timeout):
    log=RUN/('process-'+name);log.mkdir();argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
    dump(log/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
    result=P.execute(argv,log,timeout,cwd=R,mirror_stderr=True);dump(log/'terminal.json',result)
    for ch in ['stdout','stderr']:assert pin((log/('runner.'+ch)).read_bytes())==dict(bytes=result[ch+'_bytes'],sha256=result[ch+'_sha256'])
    assert result['started'] and result['stdout_EOF'] and result['stderr_EOF'] and not result['forced_cleanup'] and not any(result.get(k) for k in ['timed_out','execution_error','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'])
    print(json.dumps(dict(phase=name,exit_code=result['exit_code'],stdout_bytes=result['stdout_bytes'],stderr_bytes=result['stderr_bytes'])),flush=True)
    return result
native=json.loads((OLD/'native-summary.json').read_bytes())
original_terminal=json.loads((OLD/'process-native48/terminal.json').read_bytes())
assert original_terminal['exit_code']==0 and original_terminal['stdout_EOF'] and original_terminal['stderr_EOF']
assert native['cases']==48 and native['failed']==[] and native['observed_gaps']==0
actual=phase('pure48',OBS/'pure.py',['--project',PROJECT,'--native',OLD/'native','--reference',PROJECT/'reference/observations.jsonl.gz','--reference-report',PROJECT/'reference/report.json','--output',RUN/'pure'],1200)
summary=dict(schema='heptatorch.unified3128.recovered-original48-independent-pure.r121.v1',historical_outer_session='72843',historical_outer_state='UNKNOWN',original_native48_terminal=original_terminal,original_native48=native,new_pure_terminal=actual,complete_physical_restore=pin(restore.read_bytes()),original_observer_and_reference_unchanged=True,native_reexecuted=False,Torch_reexecuted=False,full_pytorch_rewrite_complete=False)
rp=RUN/'pure/report.json'
if rp.exists():
    raw=rp.read_bytes();report=json.loads(raw)
    summary['new_pure']={k:report[k] for k in ['status','cases','frames','complete_Owner_observations','cumulative_raw_Owner_bytes','process_events','Torch_import_events','native_children_started','original_native_failures_preserved','original_observed_gaps','original_native_numerical_PASS']}
    summary['new_pure']['report']=pin(raw);del raw,report;gc.collect()
summary['status']='PASS_RECOVERED_NATIVE48_AND_INDEPENDENT_PURE48' if actual['exit_code']==0 and summary.get('new_pure',{}).get('original_native_numerical_PASS') is True else 'FAIL_INDEPENDENT_PURE48'
dump(RUN/'summary.json',summary);dump(A/'summary.json',summary)
include=[RUN/'process-pure48',RUN/'summary.json',OBS,PROJECT,OLD,BUILD/'runtime.hepta',BUILD/'heptatorch',BUILD/'build.json',Path(__file__),restore]
args=['--root',RUN/'pure']
for p in include:args+=['--include',p]
args+=['--output',A/'HeptaTorch_Unified3128_RecoveredOriginal48_PureComplete_r121_v1.zip']
cap=phase('capture-complete-pure48',OBS/'archive.py',args,900)
assert cap['exit_code']==0
for row in restored['rows']:assert pin(Path(row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
dump(A/'capture-terminal.json',cap)
print(json.dumps({k:v for k,v in summary.items() if k not in ['original_native48_terminal','new_pure_terminal']}),flush=True)
raise SystemExit(0 if summary['status'].startswith('PASS_') else 1)
