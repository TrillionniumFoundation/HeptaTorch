#!/usr/bin/env python3
"""Private F64 seed conversion for existing F32 rank5..64 as_strided backward."""
import argparse,hashlib,json,os,re,resource,signal,time
from pathlib import Path
PARENT={'bytes':16419917,'sha256':'4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533'}
UNIT='layernorm_interface_r46_v1'
ROOT='source82/tools/current_runtime/source/'
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole output readback')
def replay(s,edits):
    out=s
    for e in edits:
        need(out.count(e['before'])==1,'one complete edit');out=out.replace(e['before'],e['after'])
    back=out
    for e in reversed(edits):
        need(back.count(e['after'])==1,'one complete inverse');back=back.replace(e['after'],e['before'])
    need(back==s,'complete inverse');return out
CONTRIBUTION='''fn seed64_f32_view_contribution_v1(s:mutbuf,view:u64,seed:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,view:u64,seed:u64)
  sc_output:u64 = call(s,view) {"function":"stridedretain60025_gradient_allocate"}
  sc_zero:u64 = const() {"value":0}
  sc_made:bool = compare.ne(sc_output,sc_zero)
  branch sc_made convert(s,view,seed,sc_output) zero()
block convert(cs:mutbuf,cv:u64,cseed:u64,co:u64)
  sc_copied:u64 = call(cs,cseed,co) {"function":"seed64_f32_copy_into_v1"}
  sc_cone:u64 = const() {"value":1}
  sc_ready:bool = compare.eq(sc_copied,sc_cone)
  branch sc_ready contribute(cs,cv,co) zero()
block contribute(ts:mutbuf,tv:u64,to:u64)
  sc_result:u64 = call(ts,tv,to) {"function":"stridedretain60025_contribution"}
  sc_tzero:u64 = const() {"value":0}
  sc_contributed:bool = compare.ne(sc_result,sc_tzero)
  branch sc_contributed retire(ts,to,sc_result) zero()
block retire(rs:mutbuf,ro:u64,rg:u64)
  sc_retired:u64 = call(rs,ro) {"function":"rankn_cast_ad_retire_gradient_r46_v1"}
  sc_rone:u64 = const() {"value":1}
  sc_done:bool = compare.eq(sc_retired,sc_rone)
  branch sc_done result(rg) zero()
block result(gradient:u64)
  ret(gradient)
block zero()
  sc_absent:u64 = const() {"value":0}
  ret(sc_absent)
end
'''
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    cpu=time.process_time();wall=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    need(os.nice(0)==19,'original nice19')
    raw=(a.package/(ROOT+'runtime.hepta')).read_bytes();need(pin(raw)==PARENT,'whole frozen4a70 parent')
    fs={m[1]:m[0]for m in re.finditer(r'(?m)^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',raw.decode())};need(len(fs)==4723,'complete parent population')
    kind_before='  sb_kind_ok:bool = compare.eq(sb_kind,sb_tzero)\n'
    kind_after='  sb_as_strided:u64 = const() {"value":44}\n  sb_kind_ok:bool = compare.eq(sb_kind,sb_as_strided)\n'
    mapping=[
      ('seed64_f32_leaf_backward_v1','seed64_f32_view_backward_v1',[
        (kind_before,kind_after),
        ('"function":"seed64_f32_backward_checked_v1"','"function":"seed64_f32_view_checked_v1"'),
        ('"function":"scanad3845_backward"','"function":"stridedretain60025_backward"')]),
      ('cloneretain2611_previous_stridedretain60025_backward','seed64_f32_view_checked_v1',[
        ('"function":"strided60015_shape_equal"','"function":"seed64_f32_shape_equal_v1"'),
        ('"function":"stridedretain60025_contribution"','"function":"seed64_f32_view_contribution_v1"')])]
    added=[];derivations=[]
    for old,new,changes in mapping:
        edits=[dict(before='fn '+old+'(',after='fn '+new+'(')]+[dict(before=b,after=c)for b,c in changes]
        after=replay(fs[old],edits);derivations.append(dict(kind='complete-scoped-clone',source=old,before=fs[old],after=after,edits=edits))
        added.append(dict(name=new,unit=UNIT,body=after,content=pin(after.encode())))
    added.append(dict(name='seed64_f32_view_contribution_v1',unit=UNIT,body=CONTRIBUTION,content=pin(CONTRIBUTION.encode())))
    old='backward_command';edits=[dict(before='"function":"stridedretain60025_backward"',after='"function":"seed64_f32_view_backward_v1"')]
    changed=[dict(name=old,unit=UNIT,original_unit=UNIT,before=fs[old],after=replay(fs[old],edits),edits=edits)]
    need(not {x['name']for x in added}&set(fs),'strict additive names')
    need(fs[old]in(a.package/(ROOT+'units/'+UNIT+'.hepta')).read_text(),'exact original public body in same unit')
    names=['seed64_f32_shape_equal_v1','seed64_f32_copy_into_v1','wrapped_f64_to_f32','u1524_rankn_fill_address','cumprodad3845_load','stridedretain60025_view_valid','stridedretain60025_readonly_view_valid','stridedretain60025_refresh','r45_view_ad_target','r41_rankn_external_seed_valid','strided60015_finite','stridedretain60025_gradient_allocate','stridedretain60025_contribution','stridedretain60025_chain_contribution','r43_view_chain_contribution_epoch','r43_view_epoch_capture','stridedretain60025_capture','stridedretain60025_gradient_fill','retainedlayout_leaf_contribution','stridedlayout60021_edge_contribution','r43_view_root_contribution','rankn_cast_ad_retire_gradient_r46_v1','strided60015_accumulate','finish_command']
    provider_context={n:{'body':fs[n],'content':pin(fs[n].encode())}for n in names}
    patch={'schema':'heptatorch.f32-rankn-as-strided-f64-seed.private-source-patch.v1','parent_runtime':PARENT,'changed':changed,'new_functions':added,'complete_body_derivations':derivations,'exact_unchanged_providers':provider_context,'relocated_original_functions':[],'relocated_unchanged_functions':[],
      'scope':{'entry':'only backward_command strided_execute callee; after complete existing public output/seed lookup and stridedretain60025_view_valid',
        'target':'F32 dtype0 rank5..64 kind44 as_strided; original retain<=1 and clean-status gate',
        'source':'explicit F64 dtype4 seed; original r41_rankn_external_seed_valid, count<=4096, zero incoming gradient references and finite scan retained',
        'shape':'same rank/count/every logical dimension; exact original C7 private target0/source4 shape predicate; shared shape validator unchanged',
        'metadata':'full existing strided view chain, root/UID/epoch/binding and refresh/target checks retained in original order before allocation',
        'conversion':'original view-gradient allocator creates separate dense F32 storage; unchanged C7 seed64_f32_copy_into_v1 reads actual seed strides/offset with8-byte loads and wrapped_f64_to_f32 then4-byte stores',
        'empty':'original zero-count copy and contribution paths; no seed load/conversion for empty tensors',
        'ownership':'converted private seed is not published, retained capture allocates its own copies, contribution computes a separate active-root gradient; original retire helper validates req/kind/total/gradientrefs/root before clearing only new temporary public1',
        'allocation_and_accumulation':'original contribution call point remains after saved start-node; original scatter/retained accumulation/UID binding/version/finish_command remain unchanged',
        'nonselected':'original stridedretain60025_backward unchanged for other dtype/rank/kind, invalid retain or prior nonzero status; C7 direct-leaf route remains byte-identical',
        'first_failure_boundary':'new scope preserves original view/retain, seed/shape, count/incoming, finite, refresh and root-target gate order; no change to shared validators',
        'no_global_dtype_or_shape_widening':True,'no_Python_numeric_computation':True},
      'native_executed':False,'source_VM_executed':False,'Torch_executed':False,'old_failures_unchanged':True}
    put(a.output/'PATCH.json',enc(patch))
    for x in added:put(a.output/(x['name']+'.hepta'),x['body'].encode())
    for x in changed:
        put(a.output/(x['name']+'.before.hepta'),x['before'].encode());put(a.output/(x['name']+'.after.hepta'),x['after'].encode())
    need((a.package/(ROOT+'runtime.hepta')).read_bytes()==raw,'whole original final unchanged')
    used=time.process_time()-cpu;elapsed=time.monotonic()-wall;need(used<=10 and elapsed<=15,'original bounds')
    report={'status':'PASS_COMPLETE_PRIVATE_SOURCE_PATCH_ONLY','patch':pin(enc(patch)),'changed':[x['name']for x in changed],'added':[x['name']for x in added],'CPU_seconds':used,'wall_seconds':elapsed,'native_executed':False,'source_VM_executed':False}
    put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.alarm(0)
if __name__=='__main__':main()
