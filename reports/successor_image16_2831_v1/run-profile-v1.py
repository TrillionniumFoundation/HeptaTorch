import hashlib,json,sys,types
from pathlib import Path
root=Path('/workspace/scratch/c10d27f434b9/image16-successor2831-v1')
sup=root/'support/current_runtime_process.py';raw=sup.read_bytes()
module=types.ModuleType('unchanged_current_runtime_process');module.__file__=str(sup)
exec(compile(raw,str(sup),'exec',dont_inherit=True,optimize=0),module.__dict__)
output=root/'profile-execution-v1';output.mkdir(exist_ok=False)
repo=root/'repo';helper=repo/'tools/current_runtime/successor_image16_v1'
argv=[sys.executable,'-I','-S','-B',str(helper/'profile.py'),
 '--first','/tmp/heptatorch-image16-profile-local-v1/cold-a-v1/native',
 '--second','/tmp/heptatorch-image16-profile-local-v1/cold-b-v1/native',
 '--source-inverse',str(helper/'source_inverse.py'),
 '--expected-first-build-sha256','318a4d65aed8540e7ad13ff89d48d8f1bb23419f7cb28495fe1e0dcb8505c673',
 '--expected-second-build-sha256','54ae250e52546b08a7f08c79ce79f75c6c5156c34fb6d1ad4977cb722eb567b7',
 '--expected-source-inverse-sha256','4507620242c5616ad71611d11aea724ffc55337e0a8bf47c90eef097223c8de6',
 '--output',str(root/'actual-pair-v1')]
request=dict(argv=argv,cwd=str(repo),timeout_seconds=600,original_supervisor_sha256=hashlib.sha256(raw).hexdigest())
(output/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
receipt=module.execute(argv,output,600,cwd=repo)
(output/'terminal.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
assert sup.read_bytes()==raw
print(json.dumps(receipt),flush=True)
clean=receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('running_descendants_after_cleanup')
raise SystemExit(0 if clean else 1)
