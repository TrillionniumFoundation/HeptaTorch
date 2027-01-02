#!/usr/bin/env python3
"""Exercise only the extracted read-only file auditor; no Torch or HIA execution."""
import ast,hashlib,json,os,resource,signal,stat,textwrap,threading,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'site-audit-check-v1'
FIX=Path('/tmp/heptatorch-polynomial-site-audit-fixtures-v1')
PINS={'ORIGINAL_REFERENCE_POLYNOMIAL24.v2.py':(13239,'9e1946bb55a3b41f36de1052321405a6dcd8345f91a4a97cac72f8c8770ce703'),'REFERENCE_POLYNOMIAL24.v3.py':(13694,'aede64b70adac0b9f7be406fa02dee2043815dcf195b8e148bc9b5c8669b9dce')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.stat();return [str(getattr(s,k)) for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
 need(not OUT.exists() and not FIX.exists(),'new pure auditor identity');OUT.mkdir();FIX.mkdir()
 codes={};allraw={}
 for name,w in PINS.items():
  raw=(ROOT/name).read_bytes();need((len(raw),hashlib.sha256(raw).hexdigest())==w,'complete frozen reference source')
  allraw[name]=raw;tree=ast.parse(raw);nodes=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='site'];need(len(nodes)==1,'one read-only site function')
  n=nodes[0];codes[name]=textwrap.dedent(''.join(raw.decode().splitlines(True)[n.lineno-1:n.end_lineno]))
 old,new=[allraw[n] for n in PINS]
 oldsite,newsite=[codes[n] for n in PINS]
 need(old.replace(textwrap.indent(oldsite,'        ').encode(),textwrap.indent(newsite,'        ').encode())==new,'entire worker inverse outside the exact site function')
 oldast,newast=map(ast.parse,(old,new))
 olddefs={n.name:ast.get_source_segment(old.decode(),n)for n in ast.walk(oldast)if isinstance(n,ast.FunctionDef)and n.name not in('main','site')}
 newdefs={n.name:ast.get_source_segment(new.decode(),n)for n in ast.walk(newast)if isinstance(n,ast.FunctionDef)and n.name not in('main','site','audit_one')}
 need(olddefs==newdefs,'all other complete function source bytes retained')
 cases=[]
 for kind in('complete','late_hash_refusal','late_identity_refusal','late_size_refusal','extra_file_refusal','missing_file_refusal','symlink_refusal','late_digest_exception'):
  d=FIX/kind;d.mkdir();manifest={}
  for i in range(32):
   p=d/('%02d.bin'%i);b=(bytes([i])*4096);p.write_bytes(b);need(p.read_bytes()==b,'warm exact ordinary fixture')
   manifest[p.name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),physical_decimal_strings=phys(p))
  if kind=='late_hash_refusal':manifest['31.bin']['sha256']='0'*64
  if kind=='late_identity_refusal':manifest['31.bin']['physical_decimal_strings'][1]=str(int(manifest['31.bin']['physical_decimal_strings'][1])+1)
  if kind=='late_size_refusal':manifest['31.bin']['bytes']+=1
  if kind=='extra_file_refusal':(d/'extra.bin').write_bytes(b'extra')
  if kind=='missing_file_refusal':(d/'31.bin').unlink()
  if kind=='symlink_refusal':(d/'31.bin').unlink();(d/'31.bin').symlink_to(d/'00.bin')
  mr=enc(manifest);results=[]
  for version,(name,body)in enumerate(codes.items()):
   counter={'active':0,'peak':0,'returned':0,'started':0};idents=set();lock=threading.Lock();barrier=threading.Barrier(4)if kind=='complete'and version==1 else None
   def digest(f,algorithm):
    with lock:
     counter['active']+=1;counter['started']+=1;counter['peak']=max(counter['peak'],counter['active']);idents.add(threading.get_ident());slot=counter['started']
    try:
     if barrier is not None and slot<=4:barrier.wait(timeout=2)
     if kind=='late_digest_exception'and Path(f.name).name=='31.bin':raise RuntimeError('declared late file digest fixture')
     value=hashlib.file_digest(f,algorithm)
     with lock:counter['returned']+=1
     return value
    finally:
     with lock:counter['active']-=1
   env={'a':types.SimpleNamespace(site=d),'manifest':manifest,'mr':mr,'pin':pin,'need':need,'hashlib':types.SimpleNamespace(file_digest=digest)}
   exec(compile(body,'complete-readonly-site-function','exec'),env)
   try:value=env['site']();result={'status':'PASS','value':value}
   except Exception as e:result={'status':'REFUSED','type':type(e).__name__,'message':str(e)}
   need(counter['active']==0 and not any(t.name.startswith('fixed_site_read')for t in threading.enumerate()),'all actual auditor threads joined on success and refusal')
   result['observed']={**counter,'distinct_threads':len(idents),'all_threads_joined':True};results.append(result)
  comparable=lambda r:{k:v for k,v in r.items()if k!='observed'}
  need(comparable(results[0])==comparable(results[1]),'complete original/new acceptance and refusal relation')
  if kind=='complete':need(results[1]['status']=='PASS'and results[1]['observed']['peak']==results[1]['observed']['distinct_threads']==4 and results[1]['observed']['returned']==32,'actual four workers and all32 full digest completions')
  else:need(results[1]['status']=='REFUSED','original refusal preserved')
  cases.append(dict(case=kind,original=results[0],parallel=results[1]))
 need(all((ROOT/n).read_bytes()==b for n,b in allraw.items()),'both whole controls unchanged')
 elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,'original pure-source/fixture limits')
 result=dict(schema='heptatorch.polynomial.parallel-site-audit-check.v1',status='PASS_COMPLETE_AUDITOR_INVERSE_AND_READONLY_FILE_FIXTURES',cases=cases,complete_unmodified_function_count=len(olddefs),all_actual_threads_joined=True,reference_cases_Torch_HIA_native_executed=False,limits=dict(CPU=10,wall=15,AS=268435456),CPU_seconds=used,wall_seconds=elapsed)
 raw=enc(result);p=OUT/'REPORT.json';f=p.open('xb');need(f.write(raw)==len(raw),'whole new report');f.close();need(p.read_bytes()==raw,'report exact reread');signal.alarm(0);print(json.dumps(dict(status=result['status'],cases=len(cases),report=pin(raw),CPU_seconds=used,wall_seconds=elapsed)),flush=True)
if __name__=='__main__':main()
