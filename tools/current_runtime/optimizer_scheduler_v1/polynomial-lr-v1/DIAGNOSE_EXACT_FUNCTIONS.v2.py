#!/usr/bin/env python3
"""Bounded exact-body isolation of the first PolynomialLR compiler refusal."""
import hashlib,json,os,re,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
SOURCE=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1/source-restored-v3/package/source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta'
COMPILER=B/'owner/optimizer-scheduler-v1/compact-native-v3/toolchain/stack-module-compiler'
OUT=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1/function-compiler-diagnostic-v2'
NAMES=('linearlr_command_v1','linearlr_header_valid_v1','linearlr_value_v1','linearlr_values_v1','pow192_put','powcompat_exp','powcompat_expscale','powcompat_exptail','powcompat_invc','powcompat_logc','powcompat_logtail','steplr_log_at_v1','polynomiallr_exponent_class_v1','polynomiallr_power_v1','polynomiallr_ratio_v1','polynomiallr_factor_v1','polynomiallr_value_v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 a=p.stat();b=p.read_bytes();z=p.stat()
 f=lambda x:[str(v)for v in(x.st_dev,x.st_ino,x.st_mode,x.st_uid,x.st_gid,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)]
 assert not p.is_symlink()and a.st_nlink==1 and f(a)==f(z)and len(b)==a.st_size
 if w:assert(pin(b)['bytes'],pin(b)['sha256'])==w
 return b,dict(path=str(p),content=pin(b),physical=f(a))
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),content=pin(b))
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
 assert resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)and os.getpriority(os.PRIO_PROCESS,0)==0
 signal.alarm(600);start=time.monotonic();assert not OUT.exists();OUT.mkdir()
 raw,sr=read(SOURCE,(362962,'9a31cce92f9940edb4dca37427fede74c13bb21cdffadfef53f34ab032a7df28'));cb,cr=read(COMPILER,(704512,'4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'))
 text=raw.decode();matches=list(re.finditer(r'(?m)^fn ([A-Za-z0-9_]+)\([^\n]+',text));defs={}
 for i,m in enumerate(matches):
  assert m.group(1)not in defs
  defs[m.group(1)]=text[m.start():matches[i+1].start()if i+1<len(matches)else len(text)]
 records=[];report=dict(schema='heptatorch.polynomiallr.exact-body-compiler-isolation.v2',status='STARTED',source=sr,compiler=cr,original_failed_session=70795,limits=dict(overall_wall_seconds=600,per_process_wall_seconds=120,AS_bytes=4294967296),records=records,full_image_qualification=False,native_application_executed=False,aggregate_cgroup_qualification=False)
 try:
  for i,name in enumerate(NAMES):
   body=defs[name];assert 'external()'not in body.splitlines()[0]and body.rstrip('\n').endswith('\nend')
   callees=sorted(set(re.findall(r'\{"function":"([^"]+)"\}',body)));assert name not in callees and all(x in defs for x in callees)
   imports=[]
   for target in callees:
    h=defs[target].splitlines()[0];h=re.sub(r'entry\([^)]+\)$','external()',h);assert h.endswith('external()');imports.append(h)
   unit=('hia-asm.v1 hepta.hia.program.v8 polynomial_isolation_'+str(i)+'\nexports('+name+')\n'+'\n'.join(imports)+'\n'+body).encode()
   assert unit.decode().endswith(body)and len(unit)<=1048576 and len(callees)+1<=256
   case=OUT/('%02d-%s'%(i,name));case.mkdir();source=put(case/'source.hepta',unit)
   t=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
   p=subprocess.Popen([str(COMPILER)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=case,env={'PATH':''},start_new_session=True)
   try:out,err=p.communicate(unit,timeout=min(120,600-(time.monotonic()-start)))
   except BaseException:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    out,err=p.communicate();put(case/'stdout.o',out);put(case/'stderr.bin',err);raise
   after=resource.getrusage(resource.RUSAGE_CHILDREN)
   row=dict(name=name,exact_original_body=pin(body.encode()),source=source,original_body_text=body,external_headers=imports,pid=p.pid,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True,wall_seconds=time.monotonic()-t,CPU_seconds=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),stdout=put(case/'stdout.o',out),stderr=put(case/'stderr.bin',err))
   assert row['wall_seconds']<=120 and p.poll()==p.returncode
   records.append(row);put(case/'RESULT.json',enc(row))
  assert len(records)==17 and read(SOURCE)[1]==sr and read(COMPILER)[1]==cr
  report.update(status='PASS_COMPLETE_ISOLATION_OBSERVATION',compiled=sum(x['exit_code']==0 for x in records),refused=sum(x['exit_code']!=0 for x in records),all_input_bytes_after_equal=True)
 except BaseException:report.update(status='FAIL_ISOLATION_CONTROL',error=traceback.format_exc())
 report['wall_seconds']=time.monotonic()-start;assert report['wall_seconds']<600
 put(OUT/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ['status','compiled','refused','wall_seconds','error']},sort_keys=True),flush=True)
 return int(report['status']!='PASS_COMPLETE_ISOLATION_OBSERVATION')
if __name__=='__main__':raise SystemExit(main())
