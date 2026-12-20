"""Actual Primary full480 and unchanged pure25, original1200 per phase."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
ROOT=Path(__file__).resolve().parent
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 os.umask(0o022)
 supervisor=Path('/run/heptatorch-scan3924-audit-tail-portable-v1/roundtrip-inputs-v1/tree/tmp/HeptaTorch-scan3924-native-H-v2/projection-package/basis-process.py')
 assert pin(supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('full480_original_phase_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 def phase(name,args):
  out=ROOT/name;out.mkdir(exist_ok=False);argv=[PY,'-I','-S','-B',*map(str,args)]
  (out/'request.json').write_bytes(enc(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,supervisor=pin(supervisor.read_bytes()))))
  receipt=P.execute(argv,out,1200,cwd=ROOT,mirror_stderr=False)
  (out/'terminal.json').write_bytes(enc(receipt));print(json.dumps(dict(phase=name,receipt=receipt),sort_keys=True),flush=True)
  return receipt
 native=phase('native-process-v1',[ROOT/'controller/run.py'])
 outer=ROOT/'native-actual-v1/report.json';nr=ROOT/'native-actual-v1/native/report.json'
 if not(outer.is_file()and nr.is_file()):return 1
 binding=json.loads((ROOT/'controller/binding.json').read_bytes());image=Path(binding['current_pair_root'])/'native-first/heptatorch'
 request=dict(schema='scan480.whole-raw-pure-request.v1',observer_root=str(ROOT/'observer'),observer_lock=pin((ROOT/'observer/source-lock.json').read_bytes()),
  native_root=str(nr.parent),native_report=pin(nr.read_bytes()),outer_report=dict(path=str(outer),**pin(outer.read_bytes())),
  reference=dict(path=binding['reference'],**binding['reference_pin']),image=dict(path=str(image),**pin(image.read_bytes())),output=str(ROOT/'pure-actual-v1'))
 (ROOT/'pure-request-v1.json').write_bytes(enc(request))
 pure=phase('pure-process-v1',[ROOT/'pure/run.py','--request',ROOT/'pure-request-v1.json'])
 receipts=dict(native=native,pure=pure)
 (ROOT/'actual-phase-receipts-v1.json').write_bytes(enc(receipts))
 return 0 if all(r.get('exit_code')==0 and r.get('stdout_EOF')and r.get('stderr_EOF')and not r.get('timed_out')and not r.get('forced_cleanup')and not r.get('running_descendants_after_cleanup')and not r.get('cleanup_errors')for r in receipts.values())else 1
if __name__=='__main__':raise SystemExit(main())
