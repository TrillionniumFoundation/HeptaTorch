"""Collect complete independent recovery under the unchanged1200 supervisor."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
HERE=Path(__file__).resolve().parent
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);control=HERE/'independent-recovery-v3-control';control.mkdir(exist_ok=False)
 source=HERE/'recover-durable-journal-v3.py';supervisor=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1/original-supervisor-v2/basis-process.py')
 raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 (control/'supervisor.py').write_bytes(raw);(control/'source.py').write_bytes(source.read_bytes());(control/'launcher.py').write_bytes(Path(__file__).read_bytes())
 argv=[PY,'-I','-S','-B',str(source),'--journal',str(HERE/'actual-v3-complete-custody.hcj'),'--output','/run/heptatorch-public61ee-independent-recovery-v3','--reports',str(HERE/'independent-recovery-v3-report')]
 (control/'request.json').write_bytes(enc(dict(argv=argv,cwd=str(HERE),timeout_seconds=1200,source=pin(source.read_bytes()),supervisor=pin(raw),journal=pin((HERE/'actual-v3-complete-custody.hcj').read_bytes()))))
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location('public61ee_recovery_original_supervisor',supervisor));exec(compile(raw,str(supervisor),'exec'),m.__dict__)
 receipt=m.execute(argv,control,1200,cwd=HERE,mirror_stderr=False);(control/'terminal.json').write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True));return int(not(receipt.get('exit_code')==0 and receipt.get('stdout_EOF')and receipt.get('stderr_EOF')and receipt.get('stderr_bytes')==0 and not receipt.get('forced_cleanup')and not receipt.get('cleanup_errors')and not receipt.get('running_descendants_after_cleanup')))
if __name__=='__main__':raise SystemExit(main())
