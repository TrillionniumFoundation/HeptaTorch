#!/usr/bin/env python3
import hashlib,json,re,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
S=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1/source-restored-v3/package/source82/tools/current_runtime/source'
D=B/'root-240d-recovery-v3/installed/package/source82/tools/current_runtime/source/runtime.hepta'
O=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1/dispatch-repair-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def get(s,name):
 m=re.search(r'(?m)^fn '+re.escape(name)+r'\(',s);assert m
 n=re.search(r'(?m)^fn ',s[m.end():]);return s[m.start():m.end()+n.start()if n else len(s)]
def cfg(s):
 names=re.findall(r'(?m)^block ([A-Za-z0-9_]+)\(',s);at=list(re.finditer(r'(?m)^block ',s));edges={}
 for i,m in enumerate(at):
  b=s[m.start():at[i+1].start()if i+1<len(at)else len(s)];ls=[x for x in b.splitlines()if x.startswith('  branch ')or x.startswith('  jump ')]
  edges[names[i]]=re.findall(r'([A-Za-z0-9_]+)\(',ls[-1])if ls else[]
 assert all(y in names for x in edges.values()for y in x)
 entry=re.search(r'entry\(([^)]+)\)',s).group(1);seen=set();todo=[entry]
 while todo:
  x=todo.pop()
  if x not in seen:seen.add(x);todo+=edges[x]
 return dict(entry=entry,blocks=names,edges=edges,reachable=sorted(seen),unreachable=sorted(set(names)-seen))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);st=time.monotonic();cpu=time.process_time();assert not O.exists();O.mkdir()
 raw=(S/'runtime.hepta').read_bytes();assert pin(raw)['sha256']=='8be9928bd1fa5383a7f48183b65a0690e018ce3474e2f2c2006ec6fe679de2a6'
 unit=(S/'units/f64_normalization_math_r46_v1.hepta').read_bytes();assert pin(unit)['sha256']=='9a31cce92f9940edb4dca37427fede74c13bb21cdffadfef53f34ab032a7df28'
 name='linearlr_value_v1';before=get(raw.decode(),name);assert get(unit.decode(),name)==before
 a='branch polynomial_v17 start(';b='branch polynomial_v17 constant_dispatch(';assert before.count(a)==1 and b not in before;after=before.replace(a,b);assert after.replace(b,a)==before
 d=D.read_bytes();assert pin(d)['sha256']=='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7';old=get(d.decode(),name)
 old_tail=old[old.index('block constant_dispatch'):];assert before[before.index('block constant_dispatch'):]==old_tail==after[after.index('block constant_dispatch'):]
 cb,ca=cfg(before),cfg(after);assert cb['unreachable']and not ca['unreachable']and ca['blocks']==cb['blocks']
 changed=[x for x in ca['edges']if ca['edges'][x]!=cb['edges'][x]];assert changed==['polynomial_dispatch']
 patch=dict(schema='heptatorch.polynomiallr.constant-dispatch-repair.v2',function=name,before=before,after=after,edit=dict(before=a,after=b,occurrences=1),whole_inverse=True,original_D7_function=old,complete_original_D7_blocks_preserved=True,complete_before_CFG=cb,complete_after_CFG=ca,changed_edge_block=changed,parent_runtime=pin(raw),parent_unit=pin(unit),all_numerical_operations_calls_ABI_order_unchanged=True,original70795_failure_not_reexecuted=True,native_executed=False)
 pb=enc(patch)
 with(O/'PATCH.json').open('xb')as f:assert f.write(pb)==len(pb)
 assert(O/'PATCH.json').read_bytes()==pb
 new=unit.replace(before.encode(),after.encode());assert new.replace(after.encode(),before.encode())==unit
 with(O/'REPAIRED_MATH.hepta').open('xb')as f:assert f.write(new)==len(new)
 report=dict(status='PASS_ONE_EDGE_COMPLETE_RELATION_AND_CFG',patch=pin(pb),candidate_math=pin(new),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-st,native_executed=False)
 (O/'REPORT.json').write_bytes(enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
