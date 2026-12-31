#!/usr/bin/env python3
"""Capture source preflight's actual Python and bash-syntax-only processes."""
import argparse,hashlib,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();p.write_bytes(b);assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('package','reader','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();assert not a.output.exists();a.output.mkdir();source=a.output/'source';source.mkdir();manifest=json.loads((a.package/'FIXED_READBACK_INPUTS.json').read_bytes())
 for name in['FIXED_READBACK_INPUTS.json',*manifest['files']]:
  b=(a.package/name).read_bytes()
  if name!='FIXED_READBACK_INPUTS.json':assert pin(b)==manifest['files'][name]
  t=source/name;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(b);assert t.read_bytes()==b
 argv=[sys.executable,'-I','-S','-B',str(source/'PREFLIGHT_COMPLETE_READBACK.py'),'--package',str(source),'--reader',str(a.reader),'--workflow',str(source/'scalar-result-runtime-readback.yml'),'--output',str(a.output/'result')];env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'};save(a.output/'REQUEST.json',{'argv':argv,'environment':env,'source_manifest':pin((source/'FIXED_READBACK_INPUTS.json').read_bytes()),'outer_seconds':120,'allowed_actions':'complete source reads, bash -n, fixed pure Python derivation only','formal_aggregate_MemoryMax_observed':False});start=time.monotonic();process=None;failure=None;stdout=b'';stderr=b'';code=None
 try:
  process=subprocess.Popen(argv,cwd=a.output,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);stdout,stderr=process.communicate(timeout=120);code=process.returncode
 except BaseException:
  failure=traceback.format_exc()
  if process is not None and process.poll()is None:os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate();code=process.returncode
 (a.output/'stdout.bin').write_bytes(stdout);(a.output/'stderr.bin').write_bytes(stderr);report={'pid':process.pid if process else None,'returncode':code,'reaped':process is not None and process.poll()is not None,'elapsed_seconds':time.monotonic()-start,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':process is not None and process.poll()is not None,'stderr_EOF':process is not None and process.poll()is not None,'failure':failure,'formal_aggregate_MemoryMax_observed':False,'HIA_native_executed':False,'Torch_executed':False};save(a.output/'TERMINAL.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(code!=0 or failure is not None)
if __name__=='__main__':raise SystemExit(main())
