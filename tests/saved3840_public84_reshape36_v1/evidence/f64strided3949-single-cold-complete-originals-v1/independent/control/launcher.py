"""Collect the C original84/36 independent replay with the unchanged supervisor."""
from pathlib import Path
import hashlib,importlib.util,json,os
HERE=Path(__file__).resolve().parent
J=HERE.parent
R=Path('/run/heptatorch-f64-strided-independent-v1')
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);R.mkdir(exist_ok=False);control=R/'control';control.mkdir()
 source=HERE/'recover.py';supervisor=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-tracked-leaf-v4-portable-v1/original-supervisor-v2/basis-process.py')
 raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 assert pin(source.read_bytes())==dict(bytes=24000,sha256='5a4de5aed6bc276c7f05637159ccad91cf7c4e72464697a43ee71a6e474738b1')
 journal=J/'c84-reshape36-reserved-v1.hcj';jpin=pin(journal.read_bytes());assert jpin==dict(bytes=49895220,sha256='e35fc0a867be81a20a83ffd6b4b5b821f778c889ff33532ffa1f9746a0314f4a')
 (control/'supervisor.py').write_bytes(raw);(control/'source.py').write_bytes(source.read_bytes());(control/'launcher.py').write_bytes(Path(__file__).read_bytes())
 argv=[PY,'-I','-S','-B',str(source),'--journal',str(journal),'--output',str(R/'restored'),'--reports',str(R/'reports')]
 (control/'request.json').write_bytes(enc(dict(argv=argv,cwd=str(HERE),timeout_seconds=1200,source=pin(source.read_bytes()),supervisor=pin(raw),journal=jpin)))
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location('C_original_recovery_supervisor',supervisor));exec(compile(raw,str(supervisor),'exec'),m.__dict__)
 receipt=m.execute(argv,control,1200,cwd=HERE,mirror_stderr=False);(control/'terminal.json').write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True));return int(not(receipt.get('exit_code')==0 and receipt.get('stdout_EOF')and receipt.get('stderr_EOF')and receipt.get('stderr_bytes')==0 and not receipt.get('forced_cleanup')and not receipt.get('cleanup_errors')and not receipt.get('running_descendants_after_cleanup')))
if __name__=='__main__':raise SystemExit(main())
