from pathlib import Path
import hashlib,json,sys,types

root=Path(__file__).resolve().parent
out=root/'reference-v1';out.mkdir(exist_ok=False)
supervisor=root/'current_runtime_process.py';raw=supervisor.read_bytes()
module=types.ModuleType('original_process_supervisor');module.__file__=str(supervisor)
exec(compile(raw,str(supervisor),'exec',dont_inherit=True,optimize=0),module.__dict__)
paths=[*sorted((root/'fixture').rglob('*.py')),root/'fixture/source-inverse.json',Path(__file__).resolve(),supervisor]
def pin(p):
    data=p.read_bytes();return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
before={str(p):pin(p)for p in paths}
(out/'source-inputs-before.json').write_text(json.dumps(before,sort_keys=True,indent=2)+'\n')
python='/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix/bin/python3.12'
argv=['/usr/bin/env','ATEN_CPU_CAPABILITY=avx2','OMP_NUM_THREADS=1','MKL_NUM_THREADS=1',
      python,'-I','-B',str(root/'fixture/zero-positive-overlap96.py'),
      '--mode','reference','--output',str(out/'actual')]
process=out/'process';process.mkdir()
(process/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(root/'fixture'),timeout_seconds=1200,
    unchanged_original_supervisor=pin(supervisor)),sort_keys=True,indent=2)+'\n')
terminal=module.execute(argv,process,1200,cwd=root/'fixture')
(process/'terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n')
after={str(p):pin(p)for p in paths};assert before==after
(out/'source-inputs-after.json').write_text(json.dumps(after,sort_keys=True,indent=2)+'\n')
assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
assert not terminal.get('timed_out')and not terminal.get('forced_cleanup')and not terminal.get('running_descendants_after_cleanup')
actual=json.loads((out/'actual/report.json').read_bytes())
assert actual['status']=='PASS_FRESH_PINNED_LOADED_TORCH_ZERO_POSITIVE_OVERLAP96_REFERENCE'and actual['cases']==96 and actual['backward_calls']==288
report=dict(status='PASS_ACTUAL_FRESH_FIXED_TORCH_ZERO_POSITIVE_OVERLAP96',actual=pin(out/'actual/report.json'),
    cases=96,backward_calls=288,complete_original_observer_source_inverse=True,
    all_inputs_unchanged=True,terminal=terminal,native_executed=False,
    complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
(out/'summary.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report),flush=True)
