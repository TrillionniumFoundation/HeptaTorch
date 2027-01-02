#!/usr/bin/env python3
"""Private sum view-to-lowrank leaf bridge; all old shared functions stay exact."""
import argparse,hashlib,json,os,re,resource,signal,time
from pathlib import Path
PARENT={'bytes':16382745,'sha256':'df39348008989a582657798391deb646e43caa846d3a1afe6f9f091b9efd864f'}
UNIT='normalization_cast_high_r46_v1'
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole readback')
def replay(s,edits):
    out=s
    for e in edits:
        need(out.count(e['before'])==1,'one source edit');out=out.replace(e['before'],e['after'])
    back=out
    for e in reversed(edits):
        need(back.count(e['after'])==1,'one inverse edit');back=back.replace(e['after'],e['before'])
    need(back==s,'whole inverse');return out
BRIDGE='''fn sum32_rankn_view_accumulate_v3(s:mutbuf,leaf:u64,contribution:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,leaf:u64,contribution:u64)
  va_old:u64 = call(s,leaf) {"function":"strided60015_leaf_valid"}
  va_one:u64 = const() {"value":1}
  va_old_ok:bool = compare.eq(va_old,va_one)
  branch va_old_ok previous(s,leaf,contribution) scope(s,leaf,contribution)
block scope(vs:mutbuf,vl:u64,vc:u64)
  vp:u64 = call(vs,vl) {"function":"dptr"}
  vr:u64 = call(vs,vp) {"function":"getw"}
  vo:u64 = const() {"value":576}
  vat:u64 = int.add.wrap(vp,vo)
  vt:u64 = call(vs,vat) {"function":"getw"}
  vz:u64 = const() {"value":0}
  vf:u64 = const() {"value":4}
  low:bool = compare.le(vr,vf)
  single:bool = compare.eq(vt,vz)
  status:u64 = call(vs,vz) {"function":"getw"}
  clean:bool = compare.eq(status,vz)
  real_low:bool = bool.and(low,single)
  selected:bool = bool.and(real_low,clean)
  branch selected extension(vs,vl,vc) previous(vs,vl,vc)
block extension(es:mutbuf,el:u64,ec:u64)
  extended:u64 = call(es,el,ec) {"function":"sum32_rankn_lowrank_accumulate_v3"}
  ret(extended)
block previous(ps:mutbuf,pl:u64,pc:u64)
  prior:u64 = call(ps,pl,pc) {"function":"strided60015_accumulate"}
  ret(prior)
end
'''
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    cpu=time.process_time();wall=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    raw=a.runtime.read_bytes();need({k:pin(raw)[k]for k in PARENT}==PARENT,'complete fixed df393480 parent')
    fs={m.group(1):m.group(0)for m in re.finditer(r'^fn (\w+)\([^\n]*\n.*?^end\n',raw.decode(),re.M|re.S)};need(len(fs)==4711,'complete parent population')
    mapping=[
      ('stridedretain60025_backward','sum32_rankn_view_backward_v3',[('"function":"cloneretain2611_previous_stridedretain60025_backward"','"function":"sum32_rankn_view_scatter_backward_v3"')]),
      ('cloneretain2611_previous_stridedretain60025_backward','sum32_rankn_view_scatter_backward_v3',[('"function":"strided60015_accumulate"','"function":"sum32_rankn_view_accumulate_v3"')]),
      ('retainedlayout_previous_strided60015_accumulate','sum32_rankn_lowrank_accumulate_v3',[('"function":"strided60015_leaf_valid"','"function":"r45_ad_leaf_valid"')])]
    derivations=[];new=[]
    for old,name,changes in mapping:
        edits=[dict(before='fn '+old+'(',after='fn '+name+'(')]+[dict(before=x,after=y)for x,y in changes]
        after=replay(fs[old],edits)
        derivations.append(dict(kind='complete-scoped-clone',source=old,before=fs[old],after=after,edits=edits))
        new.append(dict(name=name,unit=UNIT,body=after,content=pin(after.encode())))
    new.append(dict(name='sum32_rankn_view_accumulate_v3',unit=UNIT,body=BRIDGE,content=pin(BRIDGE.encode())))
    edits=[dict(before='"function":"stridedretain60025_backward"',after='"function":"sum32_rankn_view_backward_v3"')]
    name='sum32_rankn_backward_v2';after=replay(fs[name],edits)
    changed=[dict(name=name,unit=UNIT,before=fs[name],after=after,edits=edits)]
    need(all(x['name']not in fs for x in new),'strict private added names')
    patch=dict(schema='heptatorch.sum-rankn-view-to-lowrank-leaf.private-source-patch.v1',parent_runtime=pin(raw),changed=changed,new_functions=new,complete_body_derivations=derivations,
       scope={'entry':'only sum32_rankn_backward_v2 view branch','new_domain':'F32 rank0..4 base admitted by complete r45_ad_leaf_valid; complete strided60015_gradient_valid and same-shape contribution',
              'old_success':'complete original strided60015_leaf_valid success routes to original accumulator unchanged',
              'complete_original_predicates':['r45_ad_leaf_valid','strided60015_gradient_valid','strided60015_shape_equal','strided60015_binding_valid'],
              'gradient_arithmetic':'original strided60015_add_gradient, exact operand order, then original bump_version',
              'first_gradient':'original contribution reference retain, UID/flag/publish transition, full binding verification',
              'no_global_validator_changes':True,'no_typed_seed_conversion':True,
              'all_original_shared_functions_unchanged':True,'all_old_calls_in_three_clones_preserved_except_declared_callee_edges':True},
       native_executed=False,source_VM_executed=False,Torch_executed=False,old_failed_jobs_unchanged=True)
    put(a.output/'PATCH.json',enc(patch))
    for row in new:put(a.output/(row['name']+'.hepta'),row['body'].encode())
    for row in changed:
        put(a.output/(row['name']+'.before.hepta'),row['before'].encode());put(a.output/(row['name']+'.after.hepta'),row['after'].encode())
    need(a.runtime.read_bytes()==raw,'whole original source final unchanged')
    used=time.process_time()-cpu;elapsed=time.monotonic()-wall;need(used<=10 and elapsed<=15,'original resource limits')
    report=dict(status='PASS_COMPLETE_SOURCE_PATCH_GENERATION_ONLY',patch=pin(enc(patch)),changed_functions=[x['name']for x in changed],new_functions=[x['name']for x in new],CPU_seconds=used,wall_seconds=elapsed,native_executed=False,source_VM_executed=False)
    put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.alarm(0)
if __name__=='__main__':main()
