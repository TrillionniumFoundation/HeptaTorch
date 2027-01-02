#!/usr/bin/env python3
"""Scoped F64 explicit seeds for admitted F32 rank5..64 direct leaves."""
import argparse,hashlib,json,os,re,resource,signal,time
from pathlib import Path
PARENT={'bytes':16395548,'sha256':'3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b'}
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
WRAPPER='''fn seed64_f32_leaf_backward_v1(s:mutbuf,node:u64,seed:u64,retain:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,seed:u64,retain:u64)
  sb_zero:u64 = const() {"value":0}
  sb_one:u64 = const() {"value":1}
  sb_retain_ok:bool = compare.le(retain,sb_one)
  sb_explicit:bool = compare.ne(seed,sb_zero)
  sb_inspect:bool = bool.and(sb_retain_ok,sb_explicit)
  branch sb_inspect clean(s,node,seed,retain) previous(s,node,seed,retain)
block clean(cs:mutbuf,cn:u64,cseed:u64,cr:u64)
  sb_czero:u64 = const() {"value":0}
  sb_status:u64 = call(cs,sb_czero) {"function":"getw"}
  sb_clean:bool = compare.eq(sb_status,sb_czero)
  branch sb_clean target(cs,cn,cseed,cr) previous(cs,cn,cseed,cr)
block target(ts:mutbuf,tn:u64,tseed:u64,tr:u64)
  sb_tp:u64 = call(ts,tn) {"function":"dptr"}
  sb_rank:u64 = call(ts,sb_tp) {"function":"getw"}
  sb_dtype_offset:u64 = const() {"value":576}
  sb_dtype_at:u64 = int.add.wrap(sb_tp,sb_dtype_offset)
  sb_dtype:u64 = call(ts,sb_dtype_at) {"function":"getw"}
  sb_kind_offset:u64 = const() {"value":40}
  sb_kind_at:u64 = int.add.wrap(sb_tp,sb_kind_offset)
  sb_kind:u64 = call(ts,sb_kind_at) {"function":"getw"}
  sb_tzero:u64 = const() {"value":0}
  sb_four:u64 = const() {"value":4}
  sb_sixtyfour:u64 = const() {"value":64}
  sb_rank_min:bool = compare.gt(sb_rank,sb_four)
  sb_rank_max:bool = compare.le(sb_rank,sb_sixtyfour)
  sb_rank_ok:bool = bool.and(sb_rank_min,sb_rank_max)
  sb_dtype_ok:bool = compare.eq(sb_dtype,sb_tzero)
  sb_kind_ok:bool = compare.eq(sb_kind,sb_tzero)
  sb_typed_leaf:bool = bool.and(sb_dtype_ok,sb_kind_ok)
  sb_target_ok:bool = bool.and(sb_rank_ok,sb_typed_leaf)
  branch sb_target_ok seed_type(ts,tn,tseed,tr) previous(ts,tn,tseed,tr)
block seed_type(ss:mutbuf,sn:u64,sseed:u64,sr:u64)
  sb_sp:u64 = call(ss,sseed) {"function":"dptr"}
  sb_so:u64 = const() {"value":576}
  sb_sa:u64 = int.add.wrap(sb_sp,sb_so)
  sb_sd:u64 = call(ss,sb_sa) {"function":"getw"}
  sb_f64:u64 = const() {"value":4}
  sb_source_ok:bool = compare.eq(sb_sd,sb_f64)
  branch sb_source_ok extension(ss,sn,sseed,sr) previous(ss,sn,sseed,sr)
block extension(es:mutbuf,en:u64,eseed:u64,er:u64)
  sb_extended:u64 = call(es,en,eseed,er) {"function":"seed64_f32_backward_checked_v1"}
  ret(sb_extended)
block previous(ps:mutbuf,pn:u64,pseed:u64,pr:u64)
  sb_original:u64 = call(ps,pn,pseed,pr) {"function":"scanad3845_backward"}
  ret(sb_original)
end
'''
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    cpu=time.process_time();wall=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    need(os.nice(0)==19,'original nice19')
    raw=(a.package/(ROOT+'runtime.hepta')).read_bytes();need(pin(raw)==PARENT,'whole fixed3c6 parent')
    fs={m[1]:m[0]for m in re.finditer(r'(?m)^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',raw.decode())};need(len(fs)==4715,'complete parent population')
    shape_before='  v12:bool = compare.eq(v8,v11)\n'
    shape_after='''  seed_shape_f32:u64 = const() {"value":0}
  seed_shape_f64:u64 = const() {"value":4}
  seed_shape_target:bool = compare.eq(v8,seed_shape_f32)
  seed_shape_source:bool = compare.eq(v11,seed_shape_f64)
  v12:bool = bool.and(seed_shape_target,seed_shape_source)
'''
    load_before='  a18:u64 = call(explicit_s,explicit_source,explicit_index,explicit_width) {"function":"cumprodad3845_load"}\n'
    load_after='''  seed_source_width:u64 = const() {"value":8}
  a18:u64 = call(explicit_s,explicit_source,explicit_index,seed_source_width) {"function":"cumprodad3845_load"}
'''
    convert_before='  branch a22 write(explicit_s,explicit_source,explicit_output,explicit_count,explicit_width,explicit_index,a18) zero()\n'
    convert_after='''  branch a22 convert(explicit_s,explicit_source,explicit_output,explicit_count,explicit_width,explicit_index,a18) zero()
block convert(convert_s:mutbuf,convert_source:u64,convert_output:u64,convert_count:u64,convert_width:u64,convert_index:u64,convert_word:u64)
  seed_converted:u64 = call(convert_word) {"function":"wrapped_f64_to_f32"}
  jump write(convert_s,convert_source,convert_output,convert_count,convert_width,convert_index,seed_converted)
'''
    mapping=[
      ('scanad3845_backward','seed64_f32_backward_checked_v1',[
        ('"function":"scanad3845_seed"','"function":"seed64_f32_seed_valid_v1"'),
        ('"function":"scanad3845_backward_body"','"function":"seed64_f32_backward_body_v1"')]),
      ('scanad3845_seed','seed64_f32_seed_valid_v1',[
        ('"function":"ranknmmad3128_shape_equal"','"function":"seed64_f32_shape_equal_v1"')]),
      ('ranknmmad3128_shape_equal','seed64_f32_shape_equal_v1',[(shape_before,shape_after)]),
      ('scanad3845_backward_body','seed64_f32_backward_body_v1',[
        ('"function":"scanad3845_copy"','"function":"seed64_f32_copy_v1"')]),
      ('scanad3845_copy','seed64_f32_copy_v1',[
        ('"function":"scanad3845_copy_into"','"function":"seed64_f32_copy_into_v1"')]),
      ('scanad3845_copy_into','seed64_f32_copy_into_v1',[(load_before,load_after),(convert_before,convert_after)])]
    added=[];derivations=[]
    for old,new,changes in mapping:
        edits=[dict(before='fn '+old+'(',after='fn '+new+'(')]+[dict(before=b,after=c)for b,c in changes]
        after=replay(fs[old],edits);derivations.append(dict(kind='complete-scoped-clone',source=old,before=fs[old],after=after,edits=edits))
        added.append(dict(name=new,unit=UNIT,body=after,content=pin(after.encode())))
    added.append(dict(name='seed64_f32_leaf_backward_v1',unit=UNIT,body=WRAPPER,content=pin(WRAPPER.encode())))
    old='backward_command';edits=[dict(before='"function":"scanad3845_backward"',after='"function":"seed64_f32_leaf_backward_v1"')]
    changed=[dict(name=old,unit=UNIT,original_unit='scan3920v1_21',before=fs[old],after=replay(fs[old],edits),edits=edits)]
    need(not {x['name']for x in added}&set(fs),'strict additive names')
    unit21=(a.package/(ROOT+'units/scan3920v1_21.hepta')).read_text()
    local={m[1]:m[0]for m in re.finditer(r'(?m)^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n',unit21)}
    local_calls={n:set(re.findall(r'"function":"([^"]+)"',t))for n,t in local.items()}
    moved={'backward_command'};move_rounds=[]
    while True:
        extra={n for n,cs in local_calls.items()if cs&moved}-moved
        if not extra:break
        move_rounds.append(sorted(extra));moved|=extra
    move_names=[n for n in local if n in moved]
    need(move_names==['backward_command','dtype_original_object_command','object_command'],'exact minimal within-unit caller closure')
    need(all(local[n]==fs[n]for n in move_names),'whole unchanged placement bodies')
    relocated=[{'name':n,'from_unit':'scan3920v1_21','to_unit':UNIT,'reason':'complete minimal original caller closure eliminates module cycle while preserving64 units and256 declarations'}for n in move_names]
    moved_unchanged=[{'name':n,'from_unit':'scan3920v1_21','to_unit':UNIT,'body':fs[n],'content':pin(fs[n].encode())}for n in move_names if n!='backward_command']
    provider_context={n:{'body':fs[n],'content':pin(fs[n].encode())}for n in ['wrapped_f64_to_f32','u1524_rankn_fill_address','cumprodad3845_load','cumprodad3845_store','scanad3845_allocate','scanad3845_accumulate','scanad3845_accumulate_leaf','scanad3845_input','scanad3845_chain','scanad3845_preflight','scanad3845_leaf']}
    patch={'schema':'heptatorch.f32-rankn-direct-leaf-f64-seed.private-source-patch.v1','parent_runtime':PARENT,'changed':changed,'new_functions':added,'complete_body_derivations':derivations,'exact_unchanged_providers':provider_context,
      'relocated_original_functions':relocated,'relocated_unchanged_functions':moved_unchanged,'complete_local_caller_closure_rounds':move_rounds,
      'scope':{'entry':'only backward_command execute callee after existing public output/seed lookup',
        'target':'F32 dtype0 rank5..64 kind0 direct leaf; original retain<=1 and clean-status gate',
        'source':'explicit F64 dtype4 seed; complete original scanad3845_input and requires_grad0 retained before copy',
        'shape':'same rank/count/every logical dimension; only the private clone substitutes exact target0/source4 dtype pair',
        'metadata':'original full chain/leaf/binding and preflight gates retained; shared validators unchanged',
        'conversion':'source actual checked address and8-byte load, original status check, complete unchanged wrapped_f64_to_f32, original4-byte destination store',
        'empty':'original count loop performs no seed read or conversion for zero elements',
        'allocation_and_accumulation':'original allocator, shared1, first-gradient copy/layout/version, retain UID binding and repeated-add/version paths unchanged',
        'nonselected':'original scanad3845_backward unchanged for implicit seed, other dtype/rank/kind, invalid retain or prior nonzero status',
        'first_failure_boundary':'new scope selected only after existing complete public-node lookups; original retain, chain, seed input/shape and preflight order retained before allocation',
        'no_global_dtype_or_shape_widening':True,'no_Python_numeric_computation':True},
      'native_executed':False,'source_VM_executed':False,'Torch_executed':False,'old_failures_unchanged':True}
    put(a.output/'PATCH.json',enc(patch))
    for x in added:put(a.output/(x['name']+'.hepta'),x['body'].encode())
    for x in changed:
        put(a.output/(x['name']+'.before.hepta'),x['before'].encode());put(a.output/(x['name']+'.after.hepta'),x['after'].encode())
    for x in moved_unchanged:put(a.output/(x['name']+'.unchanged.hepta'),x['body'].encode())
    need((a.package/(ROOT+'runtime.hepta')).read_bytes()==raw,'whole original final unchanged')
    used=time.process_time()-cpu;elapsed=time.monotonic()-wall;need(used<=10 and elapsed<=15,'original bounds')
    report={'status':'PASS_COMPLETE_PRIVATE_SOURCE_PATCH_ONLY','patch':pin(enc(patch)),'changed':[x['name']for x in changed],'added':[x['name']for x in added],'relocations':patch['relocated_original_functions'],'CPU_seconds':used,'wall_seconds':elapsed,'native_executed':False,'source_VM_executed':False}
    put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.alarm(0)
if __name__=='__main__':main()
