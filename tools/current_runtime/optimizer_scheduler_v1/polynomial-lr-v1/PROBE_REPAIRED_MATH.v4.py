#!/usr/bin/env python3
"""Compile the repaired whole unit and eight exact diagnostic bodies."""
import hashlib,json,os,re,resource,signal,subprocess,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1')
S=B/'polynomial-lr-v1/dispatch-repair-v2/REPAIRED_MATH.hepta';C=B/'compact-native-v3/toolchain/stack-module-compiler';O=B/'polynomial-lr-v1/repaired-compiler-observation-v4'
NAMES=('linearlr_value_v1','pow192_put','powcompat_expscale','powcompat_exptail','powcompat_invc','powcompat_logc','powcompat_logtail','polynomiallr_exponent_class_v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return dict(path=str(p),content=pin(b))
def main():
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(600)
 assert resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)and os.getpriority(os.PRIO_PROCESS,0)==0
 st=time.monotonic();assert not O.exists();O.mkdir();raw=S.read_bytes();compiler=C.read_bytes()
 assert pin(raw)['sha256']=='7680fe9df32867da8d6b9b3cba3ca1809f18bebf201f07d3a96ba6eac8e44926'and pin(compiler)['sha256']=='4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'
 s=raw.decode();mm=list(re.finditer(r'(?m)^fn ([A-Za-z0-9_]+)\([^\n]+',s));defs={m.group(1):s[m.start():mm[i+1].start()if i+1<len(mm)else len(s)]for i,m in enumerate(mm)};assert len(defs)==len(mm)
 cases=[('complete_repaired_math',raw)]
 for i,name in enumerate(NAMES):
  body=defs[name];names=sorted(set(re.findall(r'\{"function":"([^"]+)"\}',body)));heads=[re.sub(r'entry\([^)]+\)$','external()',defs[n].splitlines()[0])for n in names];assert all(h.endswith('external()')for h in heads)
  unit=('hia-asm.v1 hepta.hia.program.v8 polynomial_probe_'+str(i)+'\nexports('+name+')\n'+''.join(h+'\n'for h in heads)+body).encode();assert unit.decode().endswith(body);cases.append((name,unit))
 rows=[]
 for i,(name,unit)in enumerate(cases):
  d=O/('%02d-%s'%(i,name));d.mkdir();inp=put(d/'source.hepta',unit);assert len(unit)<=1048576;t=time.monotonic();u=resource.getrusage(resource.RUSAGE_CHILDREN)
  p=subprocess.Popen([str(C)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,cwd=d,env={'PATH':''})
  try:a,b=p.communicate(unit,timeout=min(120,600-(time.monotonic()-st)))
  except BaseException:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   a,b=p.communicate();put(d/'stdout.o',a);put(d/'stderr.bin',b);raise
  v=resource.getrusage(resource.RUSAGE_CHILDREN);row=dict(name=name,source=inp,pid=p.pid,exit_code=p.returncode,wait_returned=True,stdout_EOF=True,stderr_EOF=True,stdout=put(d/'stdout.o',a),stderr=put(d/'stderr.bin',b),CPU_seconds=v.ru_utime+v.ru_stime-u.ru_utime-u.ru_stime,wall_seconds=time.monotonic()-t);assert row['wall_seconds']<=120 and len(a)<=1048576
  rows.append(row);put(d/'RESULT.json',enc(row))
 assert len(rows)==9 and S.read_bytes()==raw and C.read_bytes()==compiler
 ok=all(x['exit_code']==0 and x['stdout']['content']['bytes']>0 and x['stderr']['content']['bytes']==0 for x in rows)
 report=dict(schema='heptatorch.polynomiallr.repaired-math-compiler-observation.v4',status='PASS_ALL9_REPAIRED_SOURCE_COMPILATIONS'if ok else'FAIL_REPAIRED_SOURCE_COMPILATIONS',records=rows,source=pin(raw),compiler=pin(compiler),old70795_and_isolation_failures_unchanged=True,full_image_application_cgroup_qualification=False,limits=dict(overall_wall_seconds=600,per_call_wall_seconds=120,AS_bytes=4294967296),wall_seconds=time.monotonic()-st)
 put(O/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),wall_seconds=report['wall_seconds'])),flush=True);return int(not ok)
if __name__=='__main__':raise SystemExit(main())
