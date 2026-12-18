"""Read complete fixed parents and preserve an unqualified disjoint source join."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
_arguments=argparse.ArgumentParser(allow_abbrev=False)
_arguments.add_argument('--work',type=Path,required=True)
WORK=_arguments.parse_args().work.absolute()
OUT=WORK/'source'
PARENTS={
 'common':dict(path=str(WORK/'parent3335/predecessor3324/aggregate.hepta'),bytes=10890086,sha256='bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548',functions=3324),
 'training':dict(path=str(WORK/'training/aggregate.hepta'),bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c',functions=3368),
 'private_version':dict(path=str(WORK/'parent3335/aggregate.hepta'),bytes=10930800,sha256='07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad',functions=3335),
 'f32':dict(path=str(WORK/'f32-base/aggregate.hepta'),bytes=10960271,sha256='d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a',functions=3348),
}
HELPER=ROOT/'tools/current_runtime/f64_training_joint3368_v2/basis-graft3271.py'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary whole parent '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole parent '+str(p));return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete parent read')
h=read(HELPER);need(pin(h)==dict(bytes=7914,sha256='5939fa392bf6d7b468a3c1529595746b7182b68ef42f05efaf9781930977b76c'),'whole original function splitter')
sp=importlib.util.spec_from_file_location('joint3392_complete_original_graft_helpers',HELPER);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
raw={};maps={}
for name,spec in PARENTS.items():
 b=read(spec['path']);need(pin(b)=={k:spec[k] for k in ('bytes','sha256')},'entire fixed parent '+name);raw[name]=b;maps[name]=M.bodies(b,spec['functions'])
base,low,mid,high=(maps[n] for n in ('common','training','private_version','f32'))
need(set(base)<=set(low) and set(base)<=set(mid) and set(mid)<=set(high),'all complete parent function populations')
lc={n for n in base if base[n]!=low[n]};hc={n for n in base if base[n]!=high[n]};la=set(low)-set(base);ha=set(high)-set(base)
conflicts=sorted(lc&hc);collisions=sorted(la&ha)
need(not conflicts and not collisions,'both entire-source changes and additions must be disjoint')
mid_changes={'ranknf64partial_apply', 'ranknf64partial_matmul', 'ranknf64partial_execute', 'ranknf64partial_unary'}
f32_changes={'ranknf64prefix_previous_ranknf64suffix_graph', 'ranknf64suffix_forward', 'ranknf64partial_copy_seed', 'ranknmmad3128_node', 'partial_command', 'ranknf64partialversion_allocate_admit', 'ranknf64partialversion_unary_step', 'ranknf64prefix_leaf', 'ranknf64suffix_step', 'ranknf64prefix_previous_ranknf64suffix_chain', 'ranknf64suffix_local', 'ranknf64partialversion_words'}
need({n for n in base if mid[n]!=base[n]}==mid_changes,'all four complete private-version replacements')
need({n for n in mid if high[n]!=mid[n]}==f32_changes,'all twelve whole F32 replacements, including new private-version helpers')
expected_high=mid_changes|(f32_changes&set(base))
print(json.dumps(dict(status='OBSERVED_COMPLETE_PARENT_DIFFS',training_changed=len(lc),training_added=len(la),high_changed=len(hc),high_added=len(ha),F32_changes_to_private_version_additions=sorted(f32_changes-set(base)))),flush=True)
need(hc==expected_high and len(lc)==11 and len(la)==44 and len(hc)==13 and len(ha)==24,'exact complete common-parent and staged component deltas')
current=dict(high)
for name in lc:need(high[name]==base[name],'whole unchanged high-side training target');current[name]=low[name]
added=[n for n in low if n in la]
for name in added:need(name not in current,'fresh complete training declaration');current[name]=low[name]
source=raw['f32'];changed=[n for n in high if current[n]!=high[n]];replacements={}
for name in changed:
 need(source.count(high[name])==1,'unique whole-body training edit')
 replacements[name]=dict(original=high[name].decode(),replacement=current[name].decode(),original_identity=pin(high[name]),replacement_identity=pin(current[name]))
 source=source.replace(high[name],current[name],1)
suffix=b''.join(current[n] for n in added);source+=suffix
need(len(current)==3392 and M.bodies(source,3392)==current,'complete unqualified3392 source population')
inverse=source[:-len(suffix)]
for name in reversed(changed):need(inverse.count(current[name])==1,'whole high-parent inverse cardinality');inverse=inverse.replace(current[name],high[name],1)
need(inverse==raw['f32'],'every original3348 byte restored')
projection=M.HEADER+b''.join(base[n] if n in hc else current[n] for n in low)
need(projection==raw['training'],'every original3368 byte restored in original order')
training_reconstructed=raw['common']
for name in changed:training_reconstructed=training_reconstructed.replace(base[name],low[name],1)
training_reconstructed+=suffix
need(training_reconstructed==raw['training'],'entire3368 reconstruction from original3324 and complete training delta')
need(all(current[n]==high[n] for n in high if n not in lc),'all unrelated high-parent bytes preserved')
need(all(current[n]==low[n] for n in low if n not in hc),'all unrelated low-parent bytes preserved')
for name,spec in PARENTS.items():need(read(spec['path'])==raw[name],'all complete parents unchanged')
need(read(HELPER)==h,'entire original parser unchanged')

# Reconstruct the entire previously observed 3392 source before adding Q60.
joined3392=source
map3392=current
need(pin(joined3392)==dict(bytes=11107213,sha256='e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e'),'entire actual Primary3392 source reproduced')
delta=b''.join(low[n] for n in low if n in lc)+suffix
need(pin(delta)==dict(bytes=178562,sha256='018258865bf8b2b8eef64944e9ccb5ac243aac5ae4f86abf2ff41c79fc227316'),'complete original training delta')
ROOT=HERE.parents[2]
COMPONENT=ROOT/'tools/current_runtime/training_f32_joint3395_v1'
MATH=OUT.parent/'math-source'
q_source=read(MATH/'aggregate.hepta')
q_report_raw=read(MATH/'source-admission.json')
q_report=json.loads(q_report_raw)
q_inverse_raw=read(MATH/'whole-parent-inverse.json')
q_inverse=json.loads(q_inverse_raw)
need(q_report['status']=='PASS_COMPLETE_SOURCE_INVERSE' and q_report['functions']==3351
     and q_report['parent']==pin(raw['f32']) and q_report['source']==pin(q_source)
     and q_report['complete_parent_inverse'] and q_report['all3351_function_SSA_checked']
     and q_report['whole_call_arities_and_DAG_checked'] and q_report['all_inputs_unchanged']
     and not q_report['native_executed'] and not q_report['numerically_qualified'],'actual complete source-only Q60 component admission')
need(q_report['whole_parent_inverse']==pin(q_inverse_raw) and q_inverse['source']==pin(q_source)
     and q_inverse['restored_parent']==pin(raw['f32']) and q_inverse['complete_parent_inverse'],'whole component inverse matches complete sources')
qmap=M.bodies(q_source,3351)
math_changed='ranknf32nonleafmath_forward_word'
math_added=['ranknf32nonleafmath_q60mul','ranknf32nonleafmath_q60ratio','ranknf32nonleafmath_tanh_word']
need(set(qmap)-set(high)==set(math_added) and {n for n in high if qmap[n]!=high[n]}=={math_changed},'all and only complete Q60 changes')
need(q_inverse['whole_before'].encode()==high[math_changed] and q_inverse['whole_after'].encode()==qmap[math_changed]
     and q_inverse['append_order']==math_added and q_report['added']==math_added,'whole numerical functions and exact order')
math_suffix=b''.join(qmap[n] for n in math_added)
need(q_source.endswith(math_suffix) and pin(math_suffix)==q_inverse['appended'],'entire numerical suffix')
restored_math=q_source[:-len(math_suffix)]
need(restored_math.count(qmap[math_changed])==1,'one whole numerical inverse')
restored_math=restored_math.replace(qmap[math_changed],high[math_changed],1)
need(restored_math==raw['f32'],'every original3348 byte independently recovered')
need(math_changed not in lc and not set(math_added)&set(low),'independent numerical and training edits')
current=dict(qmap)
source=q_source
for name in changed:
    need(qmap[name]==base[name] and source.count(qmap[name])==1,'unchanged entire Q60-side training target')
    source=source.replace(qmap[name],low[name],1)
    current[name]=low[name]
for name in added:
    need(name not in current,'fresh complete training declaration')
    current[name]=low[name]
source+=suffix
need(len(current)==3395 and M.bodies(source,3395)==current,'every complete final source byte and function')
inverse=source[:-len(suffix)]
for name in reversed(changed):
    need(inverse.count(current[name])==1,'unique whole3351 inverse body')
    inverse=inverse.replace(current[name],qmap[name],1)
need(inverse==q_source,'every original3351 byte restored')
projection=M.HEADER+b''.join(base[n] if n in hc else current[n] for n in low)
need(projection==raw['training'],'every complete3368 byte and original order restored')
previous=M.HEADER+b''.join(map3392[n] if n==math_changed else current[n] for n in map3392)
need(previous==joined3392 and set(current)-set(map3392)==set(math_added),'every actual3392 byte recovered')
need(all(current[n]==qmap[n] for n in qmap if n not in lc),'every unrelated3351 body remains exact')
need(all(current[n]==low[n] for n in low if n not in hc),'every unrelated3368 training body remains exact')
def module(path,name):
    before=read(path)
    sp=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(sp)
    sys.modules[name]=value
    sp.loader.exec_module(value)
    need(read(path)==before,'entire imported checker unchanged')
    return value

index_raw=read(COMPONENT/'inputs-lock.json')
index=json.loads(index_raw)
inputs={str(COMPONENT/'inputs-lock.json'):pin(index_raw)}
for rel,want in index['files'].items():
    p=Path(rel)
    need(not p.is_absolute() and '..' not in p.parts,'contained complete source input')
    target=ROOT/p
    need(pin(read(target))==want,'whole frozen component input '+rel)
    inputs[str(target)]=want
old_root=HELPER.parents[3]
old_proof_path=ROOT/'reports/f64_training_joint3368_v2/complete-source-admission.json'
old_proof_raw=read(old_proof_path)
need(pin(old_proof_raw)==dict(bytes=302415,sha256='6e9361f3f81da4871ac23d471a98e25ef5255229c3dc2e7f9500e781b08779b0'),'entire original3368 source admission')
old_proof=json.loads(old_proof_raw)
need(old_proof['source']==pin(raw['training']) and old_proof['status']=='PASS_COMPLETE_TRAINING_JOINT3368_SOURCE_ONLY','whole original training source identity')
inputs[str(old_proof_path)]=pin(old_proof_raw)
_original_prefix='/tmp/HeptaTorch-training-joint3368-source-v2/repository/'
_parent_locations={
    '/data/heptatorch-root-scalartype-reply3324-r131-v1/composed/aggregate.hepta':WORK/'parent3335/predecessor3324/aggregate.hepta',
    '/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1/composed/aggregate.hepta':WORK/'ancestral3227.hepta',
    '/tmp/HeptaTorch-training-rankn3271-paired-H-v1/build/composed/aggregate.hepta':WORK/'training3271/aggregate.hepta',
}
need(set(old_proof['parents'])==set(_parent_locations),'all three original training parents relocated explicitly')
for collection in ('inputs','parents'):
    for p,want in old_proof[collection].items():
        if collection=='inputs':
            need(p.startswith(_original_prefix),'original producer input namespace')
            rel=Path(p[len(_original_prefix):])
            need(not rel.is_absolute() and '..' not in rel.parts,'contained unchanged producer input')
            local=ROOT/rel
        else:
            local=_parent_locations[p]
        need(pin(read(local))==want,'whole original3368 producer dependency '+p)
        inputs[str(local)]=want
for p in (MATH/'aggregate.hepta',MATH/'source-admission.json',MATH/'whole-parent-inverse.json'):
    inputs[str(p)]=pin(read(p))
structure=module(old_root/'tools/current_runtime/f64_training_joint3368_v2/structure.py','joint3395_original_structure')
checker=module(old_root/structure.CHECKER,'joint3395_original_ssa')
parser=module(old_root/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py','joint3395_original_parser')
calls=module(old_root/'tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py','joint3395_original_calls')
slots=module(ROOT/'tools/current_runtime/rankn_f32_tanh3351_v1/basis-ssa-slot-checker.py','joint3395_original_slots')
highest=0
for name,body in current.items():
    checker.check_function(name,body)
    top=slots.highest_slot(body)
    need(top<=2047,'original native SSA slot ceiling '+name)
    highest=max(highest,top)
parsed=parser.parse_source(source)
need(parsed['definitions']==current and not parsed['imports'] and not parsed['exports'],'entire strict standalone production parse')
abi=calls.check_calls({n:b.decode() for n,b in qmap.items()},{n:b.decode() for n,b in current.items()})
structural=structure.structural(q_source,source)
forbidden=(b'"function":"putw"',b'"function":"put4"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b'buffer.store(',b'buffer.store_bytes(',b'buffer.try_new(',b'owner.drop(')
readonly={}
for name in M.READONLY:
    closure,ext=structure.closure(current,[name],set())
    need(not ext and all(not any(t in current[n] for t in forbidden) for n in closure),'complete readonly selection closure '+name)
    readonly[name]=closure
for name,spec in PARENTS.items():
    need(read(spec['path'])==raw[name],'all entire original parents unchanged')
need(read(HELPER)==h and all(pin(read(p))==want for p,want in inputs.items()),'all complete inputs unchanged')
OUT.mkdir(parents=True,exist_ok=False)
for filename,body in (('aggregate.hepta',source),('reproduced-joint3392.hepta',joined3392),('complete-training-delta.hepta',delta)):
    with (OUT/filename).open('xb') as f:f.write(body)
proof=dict(schema='heptatorch.training-f32-joint3395.complete-source-join.v1',
    original_parents=PARENTS,math_parent=pin(q_source),source=pin(source),functions=3395,
    changed_joint=changed,added_training=added,high_changed=sorted(hc),
    high_added=[n for n in qmap if n not in base],complete_replacements=replacements,
    training_append=pin(suffix),training_delta=pin(delta),joint3392=pin(joined3392),
    numerical_changed=math_changed,numerical_added=math_added,
    numerical_original_body=high[math_changed].decode(),numerical_replacement_body=qmap[math_changed].decode(),
    joint_parent_complete_inverse=True,training_parent_complete_ordered_projection=True,
    complete_3392_parent_inverse=True,complete_3348_math_parent_inverse=True,
    complete_training_source_reproduced=True,conflicts=[],added_name_collisions=[])
save(OUT/'complete-parent-inverse.json',proof)
report=dict(schema='heptatorch.training-f32-joint3395.source.v1',
    status='PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY',source=pin(source),functions=3395,
    graft=proof,complete_parent_inverse=pin(read(OUT/'complete-parent-inverse.json')),
    source_inputs=index,inputs=inputs,parents={s['path']:{k:s[k] for k in ('bytes','sha256')} for s in PARENTS.values()},
    original_training_source_admission=pin(old_proof_raw),actual_q60_source_admission=pin(q_report_raw),
    actual_q60_inverse=pin(q_inverse_raw),all_complete_inputs_unchanged=True,
    all3395_function_SSA_checked=True,original_native_highest_SSA_slot_limit=2047,
    actual_source_highest_SSA_slot=highest,complete_internal_call_ABI_and_DAG=abi,
    structure=structural,readonly_selection_closures=readonly,
    strict_parser={k:parsed[k] for k in ('functions','blocks','instructions')},
    native_built=False,native_executed=False,Torch_executed=False,
    complete_parent_producers_regenerated=False,actual_q60_component_producer_executed_here=True,
    previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(OUT/'source-admission.json',report)
print(json.dumps({k:report[k] for k in ('status','source','functions','actual_source_highest_SSA_slot','complete_parent_inverse')}),flush=True)
