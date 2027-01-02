#!/usr/bin/env python3
"""Original complete113/64 SOURCE gate, independent of source construction."""
import hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
os.nice(max(0,19-os.nice(0)))
root=Path('/home/qq/HeptaTorch-work/precision-graph53-half-audit-on8e-r71-v1/result-v2')
out=root.parent/'source-gate-v1'
assert not out.exists(),'new SOURCE execution output'
def pin(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
wall=time.monotonic();cpu=time.process_time()
entry=root/'ENTRY.py';before=entry.stat();raw=entry.read_bytes()
assert len(raw)==11421 and hashlib.sha256(raw).hexdigest()=='37e42fb123586509dc197fe6ec82eb3c440b25465b8950cc7343c9c75af532cb'
E=types.ModuleType('_original_complete_source');E.__file__=str(entry)
exec(compile(raw,str(entry),'exec'),E.__dict__)
c=E.load(root/'package');result=E.check(c);E.recheck(c)
assert result['status']=='PASS_COMPLETE110_SOURCE_ONLY'
assert c['profile']['source_counts']=={'functions':4738,'blocks':45900,'instructions':218093,'units_planned':64}
assert before==entry.stat() and entry.read_bytes()==raw
elapsed=time.monotonic()-wall;used=time.process_time()-cpu
assert elapsed<=15 and used<=10
report={'schema':'heptatorch.graph53.half-audit-on8e108.original-source-gate.v1','status':'PASS_ORIGINAL_COMPLETE113_64_SOURCE_GATE','source_result':result,'entry':pin(raw),'PROFILE':pin(c['data']['PROFILE.json']),'runtime':pin(c['data']['source82/tools/current_runtime/source/runtime.hepta']),'source_counts':c['profile']['source_counts'],'limits':{'CPU_seconds':10,'worker_wall_seconds':15,'outer_wall_seconds':20,'AS_bytes':268435456,'MemoryMax_bytes':268435456,'nice':19},'CPU_seconds':used,'wall_seconds':elapsed,'maxrss_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'complete113_inputs_rechecked':True,'constructor_budget_not_inherited':True,'HIA_VM_native_Torch_executed':False,'application_qualification_granted':False}
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
out.mkdir()
with(out/'REPORT.json').open('xb')as f:assert f.write(b)==len(b)
assert(out/'REPORT.json').read_bytes()==b
print(json.dumps({'status':report['status'],'report':pin(b),'CPU_seconds':used,'wall_seconds':elapsed,'maxrss_KiB':report['maxrss_KiB']}),flush=True)
