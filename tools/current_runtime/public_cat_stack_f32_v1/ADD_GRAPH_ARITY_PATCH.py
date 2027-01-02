#!/usr/bin/env python3
"""Compose the fixed classifier with the separately scoped raw81 single edge."""
import argparse,hashlib,json,re
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def put(p,x):
 b=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p.write_bytes(b);assert p.read_bytes()==b;return pin(b)
def replace(b,old,new):
 assert b.count(old)==1;a=b.replace(old,new);assert a.count(new)==1 and a.replace(new,old)==b;return a
def main():
 a=argparse.ArgumentParser()
 for n in('package','classification','output'):a.add_argument('--'+n,type=Path,required=True)
 q=a.parse_args();q.output.mkdir(parents=True,exist_ok=False);r=(q.package/'source82/tools/current_runtime/source/runtime.hepta').read_bytes();c=json.loads(q.classification.read_bytes());assert pin(r)['sha256']==c['parent_runtime']['sha256'];unit=c['unit'];changes=[dict(name=c['function'],unit=unit,before=c['before'],after=c['after'],edits=[dict(before=c['old_tail'],after=c['new_tail'])])]
 def add(name,edits):
  m=re.search(rb'^fn '+name.encode()+rb'\([^\n]*\n.*?^end\n',r,re.M|re.S);assert m;before=m[0];after=before
  for old,new in edits:after=replace(after,old.encode(),new.encode())
  assert before.splitlines()[0]==after.splitlines()[0]
  assert re.findall(rb'"function":"([^"]+)"',before)==re.findall(rb'"function":"([^"]+)"',after)
  changes.append(dict(name=name,unit=unit,before={**pin(before),'source':before.decode()},after={**pin(after),'source':after.decode()},edits=[dict(before=b,after=a)for b,a in edits]))
 add('native_f32_graph_arity_r46_v1',[('  ret(half_cast_arity)\nend\n','  rrelu_arity_kind:u64 = const() {"value":81}\n  rrelu_arity_is:bool = compare.eq(rg_arity_x4,rrelu_arity_kind)\n  rrelu_arity:u64 = select(rrelu_arity_is,rg_arity_x6,half_cast_arity)\n  ret(rrelu_arity)\nend\n')])
 old='  cgp_admitted:bool = bool.or(real_graph_payload_lease_x34,cgp_view_or_cast)\n'
 new=old+'  rrelu_edge_class:u64 = const() {"value":52}\n  rrelu_edge_is:bool = compare.eq(rpl_class,rrelu_edge_class)\n  rrelu_edge_admitted:bool = bool.or(cgp_admitted,rrelu_edge_is)\n'
 add('native_f32_owned_graph_query_r46_v1',[(old,new),('  real_graph_payload_lease_x36:u64 = select(cgp_admitted,real_graph_payload_lease_x8,real_graph_payload_lease_x35)\n','  real_graph_payload_lease_x36:u64 = select(rrelu_edge_admitted,real_graph_payload_lease_x8,real_graph_payload_lease_x35)\n')])
 after=r
 for x in changes:after=replace(after,x['before']['source'].encode(),x['after']['source'].encode())
 counts={'functions':len(re.findall(rb'^fn ',after,re.M)),'blocks':len(re.findall(rb'^block ',after,re.M)),'instructions':after.count(b' = '),'units_planned':64}
 assert counts==dict(functions=4634,blocks=45030,instructions=213096,units_planned=64)
 patch=dict(schema='heptatorch.cat-stack-rrelu.full-gradfn-patch.v1',parent_profile=c['parent_profile'],parent_runtime=c['parent_runtime'],runtime_after=pin(after),expected_counts=counts,changed_functions=[x['name']for x in changes],changes=changes,classification_relation=pin(q.classification.read_bytes()),original_ordered_calls_unchanged=True,public_classes=[50,51,52],cat_stack_next_functions_extended=False,rrelu_new_logical_arity=1,all_admission_and_lease_validation_unchanged=True,native_executed=False)
 result=put(q.output/'COMPLETE_PATCH.json',patch);print(json.dumps(dict(patch=result,runtime=pin(after),counts=counts),sort_keys=True))
if __name__=='__main__':main()
