#!/usr/bin/env python3
"""Complete unchanged-input call census, no native/model/compiler execution."""
import hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1')
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 t=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
 def timeout(*a):raise TimeoutError('original15wall')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(15)
 b=(ROOT/'ENTRY.py').read_bytes();need(pin(b)['sha256']=='5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f','fixed new ENTRY')
 E=types.ModuleType('_actual_composed_entry');E.__file__=str(ROOT/'ENTRY.py');exec(compile(b,E.__file__,'exec'),E.__dict__);c=E.load(ROOT/'package');B=c['builder'];m=E.parse(c['data'][c['profile']['source_manifest']]);rows=[];total=0
 for u in m['units']:
  path='source82/tools/current_runtime/source/'+u['path'];raw=c['data'][path];p=B.parse_source(raw,unit=True)
  calls=[t.decode()for body in p['definitions'].values()for t in B.CALL.findall(body)];imported=[n for n in calls if n in p['imports']];total+=len(imported)
  rows.append(dict(name=u['name'],source=pin(raw),defined_functions=len(p['definitions']),declared_functions=len(p['signatures']),blocks=p['blocks'],instructions=p['instructions'],imports=sorted(p['imports']),exports=p['exports'],call_instruction_count=len(calls),imported_call_instruction_count=len(imported),imported_target_counts={n:imported.count(n)for n in sorted(set(imported))}))
 need(len(rows)==64,'whole64 census');E.recheck(c);need((ROOT/'ENTRY.py').read_bytes()==b,'ENTRY unchanged')
 report=dict(schema='heptatorch.mean-broadcast.complete64-call-census.v1',status='PASS_COMPLETE64_CENSUS',profile=E.EXPECTED_PROFILE,source_counts=c['profile']['source_counts'],runtime=pin(c['data']['source82/tools/current_runtime/source/runtime.hepta']),rows=rows,imported_calls=total,all113_inputs_unchanged=True,HIA_VM_native_Torch_executed=False,limits=dict(CPU=10,wall=15,AS=256<<20),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-t)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'observed original resource bounds')
 with (HERE/'COMPLETE64_CENSUS.json').open('xb')as f:f.write(enc(report))
 signal.alarm(0);print(json.dumps(dict(status=report['status'],imported_calls=total,CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
if __name__=='__main__':main()
