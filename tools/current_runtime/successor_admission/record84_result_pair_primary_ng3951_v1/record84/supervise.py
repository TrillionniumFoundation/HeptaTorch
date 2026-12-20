#!/usr/bin/env python3
"""Collect complete record84 proof/control output and physical input identities."""
import argparse,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 s=p.stat();return dict(bytes=n,sha256=h.hexdigest(),mode=s.st_mode&4095,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)
def inputs():
 files=sorted([p for p in(ROOT/'basis').rglob('*')if p.is_file()]+list((ROOT/'source').glob('*.py'))+[ROOT/n for n in('run.py','check_controls.py','supervise.py','PROOF.md')])
 return {p.relative_to(ROOT).as_posix():pin(p)for p in files}
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--phase-timeout',type=int,default=1200);a=p.parse_args()
 out=Path(a.output);out.mkdir(parents=True,exist_ok=False);before=inputs();(out/'inputs-before.json').write_bytes(enc(before));start=time.monotonic();rows=[]
 phases=[('source',[sys.executable,'-I','-S','-B',str(ROOT/'run.py'),'--basis',str(ROOT/'basis'),'--output',str(out/'source')]),
         ('controls',[sys.executable,'-I','-S','-B',str(ROOT/'check_controls.py'),'--basis',str(ROOT/'basis'),'--output',str(out/'controls')])]
 for name,argv in phases:
  c=out/(name+'-control');c.mkdir();(c/'argv.json').write_bytes(enc(argv));t=time.monotonic();timed=False
  with(c/'stdout.bin').open('xb')as stdout,(c/'stderr.bin').open('xb')as stderr:
   child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
   (c/'started.json').write_bytes(enc(dict(pid=child.pid,argv=argv,phase_timeout_s=a.phase_timeout)))
   try:code=child.wait(timeout=a.phase_timeout)
   except subprocess.TimeoutExpired:
    timed=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=10)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  record=dict(name=name,argv=argv,exit_code=code,timed_out=timed,elapsed_s=time.monotonic()-t,stdout_eof=True,stderr_eof=True,stdout=pin(c/'stdout.bin'),stderr=pin(c/'stderr.bin'))
  rows.append(record);(c/'terminal.json').write_bytes(enc(record));print(json.dumps(dict(stage=name,exit_code=code,timed_out=timed,elapsed_s=record['elapsed_s']),sort_keys=True),flush=True)
  if code!=0 or timed:break
 after=inputs();(out/'inputs-after.json').write_bytes(enc(after));same=before==after
 passed=len(rows)==2 and all(x['exit_code']==0 and not x['timed_out']for x in rows)and same
 r=dict(schema='heptatorch.ng3951.record84-source-frame-actual.v1',status='PASS_CONDITIONAL_FUNCTIONAL_SOURCE_AND_CONTROLS'if passed else'FAIL',
   elapsed_s=time.monotonic()-start,stages=rows,complete_input_files=len(before),all_inputs_unchanged=same,
   phase_timeout_s=a.phase_timeout,native_executed=False,Torch_executed=False,original_native_source_modified=False,
   global_release_ownership_frames_proved=False,global_reference_accounting_proved=False,
   source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
 (out/'terminal.json').write_bytes(enc(r));print(json.dumps(dict(status=r['status'],elapsed_s=r['elapsed_s'],all_inputs_unchanged=same)),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
