"""Read complete fixed parents and preserve an unqualified disjoint source join."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
OUT=Path('/tmp/HeptaTorch-training-f32-joint3392-parent-audit-v3')
PARENTS={
 'common':dict(path='/data/heptatorch-root-scalartype-reply3324-r131-v1/composed/aggregate.hepta',bytes=10890086,sha256='bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548',functions=3324),
 'training':dict(path='/tmp/HeptaTorch-training-joint3368-source-v2/source/aggregate.hepta',bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c',functions=3368),
 'private_version':dict(path='/data/heptatorch-root-joint3335-r136-v1/composed/aggregate.hepta',bytes=10930800,sha256='07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad',functions=3335),
 'f32':dict(path='/data/heptatorch-native-gap-r5-f32-nonleaf3348-r137-v1/composed/aggregate.hepta',bytes=10960271,sha256='d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a',functions=3348),
}
HELPER=Path('/tmp/HeptaTorch-training-joint3368-source-v2/repository/tools/current_runtime/f64_training_joint3368_v2/basis-graft3271.py')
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
OUT.mkdir(parents=True,exist_ok=False)
delta=b''.join(low[n] for n in low if n in lc)+suffix
with (OUT/'complete-training-delta.hepta').open('xb') as f:f.write(delta)
with (OUT/'unqualified-aggregate.hepta').open('xb') as f:f.write(source)
derivation=dict(schema='heptatorch.joint3392.complete-parent-source-join.v1',parents=PARENTS,source=pin(source),training_delta=pin(delta),training_replacements=replacements,training_append_order=added,training_append=pin(suffix),high_changed=sorted(hc),high_added=[n for n in high if n in ha],whole_f32_parent_inverse=True,whole_training_parent_ordered_projection=True,whole_training_source_reproduced=True)
save(OUT/'complete-parent-inverse.json',derivation)
result=dict(schema='heptatorch.joint3392.parent-audit.v1',status='PASS_DISJOINT_COMPLETE_PARENTS_UNQUALIFIED_SOURCE_JOIN',parents=PARENTS,source=pin(source),functions=3392,training_changed=changed,training_added=added,high_changed=sorted(hc),high_added=[n for n in high if n in ha],conflicts=conflicts,added_name_collisions=collisions,complete_training_delta=pin(delta),complete_parent_inverse=pin(read(OUT/'complete-parent-inverse.json')),whole_f32_parent_inverse=True,whole_training_parent_ordered_projection=True,whole_training_source_reproduced=True,all_complete_inputs_unchanged=True,SSA_checked_here=False,ABI_checked_here=False,native_built=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(OUT/'report.json',result);print(json.dumps({k:result[k] for k in ('status','source','functions','conflicts','added_name_collisions','complete_training_delta','complete_parent_inverse')}),flush=True)
