#!/usr/bin/env python3
"""Keep the full original binding census; scope its leaf predicate to lowp Owner auditing."""
import argparse,hashlib,json,re,resource,signal,time
from pathlib import Path
RUNTIME=(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80')
PREVIOUS=(61009,'116636c9bde76d0a0c43b9da0cc42eda62a1505cae35c0311f3355b900fc208f')
LEAF=b'''fn adam_rankn_lowp_binding_leaf_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  inherited:u64 = call(s,node) {"function":"ranknmmad3128_leaf"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(inherited,one)
  branch accepted done(inherited) clean(s,node)
block clean(cs:mutbuf,cn:u64)
  zero:u64 = const() {"value":0}
  status:u64 = call(cs,zero) {"function":"getw"}
  clear:bool = compare.eq(status,zero)
  branch clear leaf(cs,cn) no()
block leaf(ls:mutbuf,ln:u64)
  valid:u64 = call(ls,ln) {"function":"adam_rankn_lowp_leaf_v1"}
  ret(valid)
block done(value:u64)
  ret(value)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(q):return(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only write')
 need(p.read_bytes()==b,'whole reread')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('runtime','patch-v3','output'):ap.add_argument('--'+n,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time();rp=Path(a.runtime);pp=Path(a.patch_v3);raw=rp.read_bytes();prior=pp.read_bytes()
 need((len(raw),pin(raw)['sha256'])==RUNTIME and(len(prior),pin(prior)['sha256'])==PREVIOUS,'complete exact source and preceding patch');out=Path(a.output);need(not out.exists(),'fresh output');d={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',raw,re.M)};need(len(d)==4627,'complete original source population');q=json.loads(prior)
 def relation(source,target,edits):
  before=d[source];after=before
  for x,y in edits:need(after.count(x)==1,'one complete source edit');after=after.replace(x,y)
  value=after
  for x,y in reversed(edits):need(value.count(y)==1,'one inverse edit');value=value.replace(y,x)
  need(value==before,'complete source inverse')
  return after,dict(source=source,target=target,before=before.decode(),after=after.decode(),edits=[dict(before=x.decode(),after=y.decode(),occurrences=1)for x,y in edits],before_pin=pin(before),after_pin=pin(after))
 for old,new,callee,newcallee in [('rankn_half_binding_count_r54_v1','adam_rankn_lowp_binding_count_v1','ranknmmad3128_leaf','adam_rankn_lowp_binding_leaf_v1'),('rankn_half_binding_census_r54_v1','adam_rankn_lowp_binding_census_v1','rankn_half_binding_count_r54_v1','adam_rankn_lowp_binding_count_v1')]:
  need(new not in d and new not in q['additions'],'fresh scoped name');after,row=relation(old,new,[(b'fn '+old.encode()+b'(',b'fn '+new.encode()+b'('),(b'"function":"'+callee.encode()+b'"',b'"function":"'+newcallee.encode()+b'"')]);q['additions'][new]=after.decode();q['clone_relations'].append(row);q['placements'][new]='scan3920v1_11.hepta'
 q['additions']['adam_rankn_lowp_binding_leaf_v1']=LEAF.decode();q['placements']['adam_rankn_lowp_binding_leaf_v1']='scan3920v1_11.hepta'
 name='adam_rankn_lowp_owner_audit_v1';need(name not in q['changed'],'only this new scoped audit caller changes');after,row=relation(name,name,[(b'"function":"rankn_half_binding_census_r54_v1"',b'"function":"adam_rankn_lowp_binding_census_v1"')]);q['changed'][name]=after.decode();q['relations'].append(row)
 q.update(schema='heptatorch.lowp-transposed-moment.scoped-source-patch.v4',previous_patch_v3=pin(prior),original_shared_census_and_count_bodies_unchanged=True,scope_binding_census='Only lowp_owner_audit calls the two exact whole clones. Every original binding UID, live-node scan, requires flag, distinct-node, dtype equality, overflow bound, saved400 equality, active/inactive and gradient validation condition is retained. Only the old leaf predicate has a complete lowp_leaf fallback after original rejection/status0.',preserved_actual_v2_failure='session99353: all four metadata/view lookup predicates passed, then half_dtype_audit returned9 because original binding_count rejected the legitimate private lowp parameter leaf')
 nd={**d,**{n:b.encode()for n,b in q['changed'].items()},**{n:b.encode()for n,b in q['additions'].items()}}
 graph={n:set(v.decode()for v in re.findall(rb'"function":"([^"]+)"',b))for n,b in nd.items()};root='adam_rankn_lowp_owner_audit_v1';seen=set();todo=list(graph[root])
 while todo:
  n=todo.pop();need(n!=root,'new scoped census does not recurse into Owner audit')
  if n in seen:continue
  seen.add(n);need(n in graph,'whole scoped callee closure');todo.extend(graph[n]-seen)
 blob=enc(q);put(out/'PATCH.json',blob);put(out/'adam_rankn_lowp_binding_leaf_v1.hepta',LEAF);need(rp.read_bytes()==raw and pp.read_bytes()==prior,'whole inputs unchanged');used,wall=time.process_time()-cpu,time.monotonic()-start;need(used<=10 and wall<15,'original source preparation limits')
 report=dict(status='PASS_COMPLETE_SCOPED_BINDING_CENSUS_PREPARATION',patch=pin(blob),parent_runtime=pin(raw),changed_original_functions=len(q['changed']),new_functions=len(q['additions']),complete_clone_relations=len(q['clone_relations']),original_census_bodies_unchanged=True,complete_owner_audit_closure=len(seen)+1,CPU_seconds=used,wall_seconds=wall,native_VM_Torch_executed=False,limits=dict(CPU=10,wall=15,AS=268435456));put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
