#!/usr/bin/env python3
"""Capture the new complete reader and durably preserve every produced byte."""
import hashlib,json,os,shutil,signal,subprocess,sys,time,zipfile
from pathlib import Path
R=Path('/workspace/heptatorch-scalar-result-contract-v1')
W=Path('/tmp/scalar-result-protocol-v1')
O=W/'positive-reader-v1'
S=W/'positive-stage-v1'
Z=R/'PROTOCOL_POSITIVE_V1_COMPLETE.zip'
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 need(shutil.disk_usage(R).free>=6*1024*1024,'complete4MiB archive plus2MiB reserve')
 need(not any(p.exists()for p in(O,S,Z)),'fresh complete replay output');S.mkdir(parents=True)
 native_zip=R/'OWNER_NATIVE_V2_COMPLETE.zip';need(pin(native_zip.read_bytes())=={'bytes':2233438,'sha256':'6d96a3c7152275bda08df477f3a4cef2d945aa453461cf8c97e65efc6ac561b1'},'whole exact original native archive')
 bound=[]
 with zipfile.ZipFile(native_zip)as z:
  for i in z.infolist():
   if i.filename.startswith('native-observation/'):
    raw=z.read(i);need((W/'owner-original'/i.filename).read_bytes()==raw,'each complete original native observation file');bound.append({'path':i.filename,**pin(raw)})
 need(len(bound)==57,'all57 original observation files')
 model=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2/CHECK_PHYSICAL_CACHE_V4.py')
 inputs={'native-root':W/'owner-original/native-observation','reference-root':W/'reference/attempt-v3','upstream-root':R/'upstream/target','protocol-admission':R/'SCALAR_PROTOCOL_ADMISSION.py','protocol-model':model,'protocol-closure':W/'source-closure/PURE_VALUE_CLOSURE.hepta','output':O}
 reader=R/'VERIFY_SCALAR_PROTOCOL_OWNER.py';need(pin(reader.read_bytes())=={'bytes':15364,'sha256':'8446ff897bb237612ace5634f2259c8c5d3429e3e773df7a54bbe847cbf47ec6'},'whole fixed reader')
 argv=[sys.executable,'-I','-S','-B',str(reader)]
 for name,p in inputs.items():argv+=['--'+name,str(p)]
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 start=time.monotonic();timed_out=False
 with(S/'stdout').open('xb')as stdout,(S/'stderr').open('xb')as stderr:
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
  try:code=child.wait(timeout=1500)
  except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=5)
  for f in(stdout,stderr):f.flush();os.fsync(f.fileno())
 elapsed=time.monotonic()-start;need(elapsed<1800,'original outer elapsed budget')
 terminal={'argv':argv,'pid':child.pid,'exit_code':code,'timed_out':timed_out,'child_reaped':True,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin((S/'stdout').read_bytes()),'stderr':pin((S/'stderr').read_bytes()),'elapsed_seconds':elapsed,'child_timeout_seconds':1500,'outer_seconds':1800,'nice':19,'native_executed':False,'Torch_executed':False,'formal_aggregate4GiB_claimed':False}
 dump(S/'PROCESS.json',terminal);dump(S/'COMPLETE_INPUT_BINDING.json',{'original_zip':pin(native_zip.read_bytes()),'all57_complete_original_files_equal':bound})
 members=[]
 for base,prefix in((S,'stage'),(O,'proof')):
  if base.exists():members.extend((p,prefix+'/'+p.relative_to(base).as_posix())for p in sorted(base.rglob('*'))if p.is_file())
 for name in('SCALAR_PROTOCOL_ADMISSION.py','VERIFY_SCALAR_PROTOCOL_OWNER.py','DERIVE_PROTOCOL_SOURCE_CLOSURE.py','PROTOCOL_READER_COMPLETE_INVERSE.json'):members.append((R/name,'controls/'+name))
 members.extend([(Path(__file__),'controls/RUN_PROTOCOL_POSITIVE_DURABLE.py'),(model,'inputs/ORIGINAL_HIA_MODEL.py')])
 for name in('PURE_VALUE_CLOSURE.hepta','COMPLETE_SOURCE_RELATION.json'):members.append((W/'source-closure'/name,'inputs/'+name))
 temporary=Z.with_suffix('.partial');rows=[];decoded=0
 with zipfile.ZipFile(temporary,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p,name in members:
   need(p.is_file()and not p.is_symlink(),'complete ordinary output');raw=p.read_bytes();decoded+=len(raw);need(decoded<=128*1024*1024,'whole decoded proof bound');z.writestr(name,raw);rows.append({'path':name,**pin(raw)})
 need(temporary.stat().st_size<=4*1024*1024 and shutil.disk_usage(R).free>=2*1024*1024,'whole durable archive and reserve')
 with zipfile.ZipFile(temporary)as z:
  need(len(z.infolist())==len(rows),'complete census')
  for row in rows:need(pin(z.read(row['path']))=={k:row[k]for k in('bytes','sha256')},'whole member CRC/SHA inverse')
 with temporary.open('rb')as f:os.fsync(f.fileno())
 os.replace(temporary,Z);fd=os.open(R,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 census={'schema':'heptatorch.scalar-result.durable-protocol-positive.v1','archive':pin(Z.read_bytes()),'members':rows,'member_count':len(rows),'decoded_bytes':decoded,'all_member_CRC_SHA_readback_equal':True,'actual_process':terminal,'status':'PASS'if code==0 and not timed_out else'FAIL','native_executed':False,'Torch_executed':False,'runtime_qualified':False}
 dump(R/'PROTOCOL_POSITIVE_V1_CENSUS.json',census);print(json.dumps({k:census[k]for k in('status','archive','member_count','decoded_bytes')},sort_keys=True));return int(code!=0 or timed_out)
if __name__=='__main__':raise SystemExit(main())
