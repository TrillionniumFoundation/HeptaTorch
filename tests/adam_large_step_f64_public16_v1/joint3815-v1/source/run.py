#!/usr/bin/env python3
"""Supervise complete public large-step observation and exact replay on joint3815."""
import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
J=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
    with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2)+'\n')
supervisor=R/'basis-process.py';raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
spec=importlib.util.spec_from_file_location('joint3815_large_step_original_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
reference=Path('/run/heptatorch-optimizer-f64-workbench-v4/large-step-complete-fixed-reference-report.json')
package=R/'package-v1';native=R/'native-v1';exact=R/'exact-v1'
phases=[('native',[package/'run_native.py','--root',J,'--build-basis','/run/heptatorch-root-reset-recovery-v2/base','--view-basis','/run/heptatorch-wide8-full14-v1/package-v4','--parent','/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta','--basis-source',J/'fixed-inputs/source3786.hepta','--output',native]),('exact',[package/'compare_component.py','--native',native,'--reference',reference,'--output',exact])]
terminals=[]
for name,args in phases:
    out=R/(name+'-supervised-v1');out.mkdir(exist_ok=False);argv=[sys.executable,'-I','-S','-B',*map(str,args)]
    save(out/'request-intent.json',dict(argv=argv,cwd=str(R),timeout_seconds=1200,supervisor=pin(raw)))
    t=P.execute(argv,out,1200,cwd=R);save(out/'terminal.json',t);terminals.append(t)
    print(json.dumps(dict(phase=name,terminal=t),sort_keys=True),flush=True)
    assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
    assert not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
report=json.loads((exact/'report.json').read_bytes());assert report['difference_count']==0
summary=dict(status='PASS_JOINT3815_COMPLETE_LARGE_STEP_REFERENCE_COMPARISON',source=pin((J/'source-v1/aggregate.hepta').read_bytes()),native=pin((J/'build-v1/native-first/heptatorch').read_bytes()),exact_report=pin((exact/'report.json').read_bytes()),**{k:report[k] for k in ('cases','cycles','snapshots','fields','frames','words','difference_count','negative_controls','audit')})
save(R/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
