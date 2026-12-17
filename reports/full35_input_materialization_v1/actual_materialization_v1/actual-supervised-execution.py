from pathlib import Path
import hashlib, json, sys, types

ROOT=Path(__file__).resolve().parent
subject=ROOT/'tools/ci/full35_image16_v1/materialize.py'
source=ROOT/'original33-execution-source-projection-v1/candidate'
original=ROOT/'original33-execution-source-projection-v1/original'
supervisor_path=source/'tests/current_runtime_process.py'
lock=json.loads((subject.parent/'inputs.json').read_bytes())
raw=supervisor_path.read_bytes()
assert hashlib.sha256(raw).hexdigest()==lock['source33']['candidate']['tests/current_runtime_process.py']['sha256']
supervisor=types.ModuleType('full35_original_input_preparation_supervisor')
supervisor.__file__=str(supervisor_path)
exec(compile(raw,str(supervisor_path),'exec'),supervisor.__dict__)
process=ROOT/'full35-materializer-actual-v1'
process.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(subject),'--candidate',str(source),
      '--original-repository',str(original),'--external-wheel',
      '/workspace/scratch/c10d27f434b9/torch-reference-recovery/selected-reference-v2/prefix/pytorch-reference-wheel.whl',
      '--validation-source','/dev/shm/heptatorch-full35-inputs-c10d-v3/restored-fixed-validation',
      '--output','/dev/shm/heptatorch-full35-inputs-c10d-v3/prepared-v1']
(process/'request.json').write_text(json.dumps({'argv':argv,'cwd':str(ROOT),'timeout_seconds':600,
    'producer_sha256':hashlib.sha256(subject.read_bytes()).hexdigest(),
    'supervisor_sha256':hashlib.sha256(raw).hexdigest(),
    'scope':'pure complete original input materialization; no HIA/Torch/numerical qualification'},indent=2,sort_keys=True)+'\n')
receipt=supervisor.execute(argv,process,600,cwd=ROOT,mirror_stderr=False)
(process/'process.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
assert receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup')
assert not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup')
print(json.dumps(receipt,sort_keys=True),flush=True)
