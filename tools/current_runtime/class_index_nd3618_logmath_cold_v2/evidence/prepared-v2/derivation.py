#!/usr/bin/env python3
"""Create an explicitly invertible successor of the full 3613 cold controller."""
import ast,gzip,hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path('/tmp/heptatorch-nd3618-logmath-cold-v2')
OLD=Path('/tmp/heptatorch-class-index-nd3613-public192-v1/native-package-v1/joint-source')
NEW=Path('/tmp/heptatorch-nd3613-logmath-v2/repository/tools/current_runtime/class_index_nd3613_logmath_v2')
OUT=ROOT/'package'
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(o):return json.dumps(o,sort_keys=True,indent=2)+'\n'
oldman=json.loads((OLD/'native-source-manifest.json').read_bytes())
old={n:(OLD/n).read_text() for n in [*oldman['files'],'native-source-manifest.json']}
for n,v in old.items():
 if n!='native-source-manifest.json':assert pin(v)==oldman['files'][n],n
newlock=json.loads((NEW/'source-lock.json').read_bytes())
new={n:(NEW/n).read_text() for n in [*newlock['files'],'source-lock.json']}
for n,v in new.items():
 if n!='source-lock.json':assert pin(v)==newlock['files'][n],n
files={'basis-nd3613/'+n:v for n,v in old.items()}
for n,v in new.items():
 if n in files:assert files[n]==v,n
 files[n]=v
SOURCE=dict(bytes=11678901,sha256='a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b')
ND=oldman['source']
records=[]
def derive(name,edits):
 before=old[name];s=before;ee=[]
 for a,b in edits:
  assert s.count(a)==1,(name,a,s.count(a))
  s=s.replace(a,b,1);ee.append(dict(before=a,after=b,count=1))
 inverse=s
 for e in reversed(ee):
  assert inverse.count(e['after'])==1,(name,e['after'])
  inverse=inverse.replace(e['after'],e['before'],1)
 assert inverse==before,name
 files[name]=s
 records.append(dict(basis='basis-nd3613/'+name,target=name,original=pin(before),derived=pin(s),changes=ee))
 return s
append=r'''        original_spatial_source=source
        source=a.output/'source'
        phase('logmath-source',HERE/'compose.py',['--parent',original_spatial_source/'aggregate.hepta','--output',source])
        admit(source/'aggregate.hepta',FIXTURE)
        corrected=json.loads(admit(source/'source-admission.json'));math=corrected['proof']
        need(corrected['status']=='PASS_COMPLETE_SPATIAL_LOGSOFTMAX_SOURCE_CORRECTION_ONLY' and
             corrected['source']==FIXTURE and corrected['functions']==3618 and corrected['all_inputs_unchanged'] and
             corrected['source_inputs']==manifest['source_producer_files'] and
             math['parent']==ND_PARENT and math['whole_parent_inverse'] and
             math['parent_source_proof']==manifest['original_spatial_source_proof'] and
             math['complete_original_parent_source_proof']==json.loads(read(HERE/'parent3613-source-admission.json')) and
             math['complete_original_ND_producer_replay']==spatial['proof'] and
             math['complete_original_ND_negative_controls']==spatial['negative_controls'] and
             math['functions']==3618 and math['parent_functions']==3613 and math['unchanged_original_functions']==3610 and
             set(math['added'])==set(manifest['new_math_functions']) and
             list(math['replacements'])==sorted(manifest['changed_math_functions']) and
             math['all18_original_ND_functions_unchanged'] and math['all3618_original_SSA_checks'] and
             math['complete_dense_source_envelope'] and math['original_SSA_ceiling']==2047 and
             math['original_max_block_arguments']==16 and math['composer_inverse']['complete_inverse'] and
             math['spatial_input_ranks']==[3,4] and math['class_axis']==1 and math['dtype']=='F32' and
             math['nonlast_maximum_initial_bits']=='ff800000' and math['maximum_ignores_unordered_inputs'] and
             math['sum_class_order_unchanged'] and math['full_eight_spatial_exp_lanes_and_scalar_tail'] and
             math['vector_logarithm_including_tail'] and math['backward_fused_subtraction'] and
             not math['original192_reference_changed'] and not math['original192_comparison_policy_changed'] and
             not math['numerical_qualification_transferred'] and not math['process_memory_accessed'] and
             len(corrected['negative_controls'])==16 and all(x['status']=='REJECTED' for x in corrected['negative_controls']) and
             not corrected['native_compilation_executed'] and not corrected['fixed_torch_reference_executed'] and
             not corrected['numerical_qualification_transferred'] and not corrected['numerically_qualified'] and
             not corrected['process_memory_accessed'],
             'complete new spatial arithmetic, all original N-D controls and unchanged public comparison')
        frozen_spatial=json.loads(read(HERE/'parent3613-source-admission.json'))
        observed_spatial=dict(spatial);frozen_spatial=dict(frozen_spatial)
        need(frozen_spatial.pop('parent_input')['sha256']==observed_spatial.pop('parent_input')['sha256']==NAN_PARENT['sha256'] and
             frozen_spatial==observed_spatial,'whole independently rerun original source proof; only explicit input path relocation')
'''
old_fixture='FIXTURE='+json.dumps(ND,separators=(',',':'))
new_fixture='FIXTURE='+json.dumps(SOURCE,separators=(',',':'))+'\nND_PARENT='+json.dumps(ND,separators=(',',':'))
derive('build.py',[
 (old_fixture,new_fixture),
 ("schema='heptatorch.class-index-spatial3613.paired-production-build.v1'","schema='heptatorch.class-index-spatial3618.paired-production-build.v2'"),
 ('fixture_only=False,whole_3613_runtime_built=False','fixture_only=False,whole_3618_runtime_built=False'),
 ("phase('parent-source',HERE/'basis-nan3595/compose.py'","phase('parent-source',HERE/'basis-nd3613/basis-nan3595/compose.py'"),
 ("read(HERE/'parent3595-source-admission.json')","read(HERE/'basis-nd3613/parent3595-source-admission.json')"),
 ("parent_source=source;source=a.output/'source'","parent_source=source;source=a.output/'original-spatial-source'"),
 ("phase('source',HERE/'compose.py'","phase('source',HERE/'basis-nd3613/compose.py'"),
 ("admit(source/'aggregate.hepta',FIXTURE)\n        spatial=","admit(source/'aggregate.hepta',ND_PARENT)\n        spatial="),
 ("spatial['source']==FIXTURE","spatial['source']==ND_PARENT"),
 ("spatial['source_inputs']==manifest['source_producer_files']","spatial['source_inputs']==manifest['original_spatial_source_producer_files']"),
 ("        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'\n",append+"        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'\n"),
 ("'--name','class-index-nd3613','--prefix','class_index_nd3613'","'--name','class-index-nd3618','--prefix','class_index_nd3618'"),
 ("build['functions']==3613","build['functions']==3618"),
 ('source=FIXTURE,functions=3613','source=FIXTURE,functions=3618'),
 ('whole_3613_runtime_built=True,HIA_native_executed=False','whole_3618_runtime_built=True,HIA_native_executed=False'),
])
derive('resource_build.py',[
 ("schema='heptatorch.class-index-spatial3613.sampled-production-build.v1'","schema='heptatorch.class-index-spatial3618.sampled-production-build.v2'"),
 ('fixture_only=False,whole_3613_runtime_built=False','fixture_only=False,whole_3618_runtime_built=False'),
 ("manifest['functions']==3613","manifest['functions']==3618"),
 ("paired['functions']==3613","paired['functions']==3618"),
 ("paired['whole_3613_runtime_built']","paired['whole_3618_runtime_built']"),
 ('units=paired[\'units\'],whole_3613_runtime_built=True','units=paired[\'units\'],whole_3618_runtime_built=True'),
])
files['native-basis-resource.py']=old['native-basis-resource.py']
files['native-builder-lock.json']=old['native-builder-lock.json']
files['logmath-build-inverses.json']=js(dict(schema='heptatorch.class-index-spatial3618.cold-inverses.v2',files=records))
v=old['verify_build.py']
v=v.replace('both complete spatial controller inverses','both complete spatial arithmetic controller inverses',1)
v=v.replace("basis=HERE/'basis-nan3595'","basis=HERE/'basis-nd3613'",1)
v=v.replace("HERE/'spatial-build-inverses.json'","HERE/'logmath-build-inverses.json'",1)
v=v.replace("'all thirteen actual spatial producer inputs'","'all twenty-two actual spatial arithmetic producer inputs'",1)
start=v.index("    need(manifest['nan_parent_source_producer_files']==old['source_producer_files']")
end=v.index("    report=dict(",start)
v=v[:start]+r'''    need(manifest['original_spatial_source_producer_files']==old['source_producer_files'] and
         manifest['nan_parent_source_producer_files']==old['nan_parent_source_producer_files'] and
         manifest['original_composer_files']==old['original_composer_files'] and
         manifest['complete_math_function_inverses']==old['complete_math_function_inverses'] and
         manifest['composition_parents']==old['composition_parents'] and
         manifest['previous_combined_source']==old['previous_combined_source'] and
         manifest['nan_parent_source_proof']==old['nan_parent_source_proof'] and
         manifest['original_spatial_source_proof']==pin(read(HERE/'parent3613-source-admission.json')) and
         manifest['original_spatial_source']==old['source'] and
         manifest['functions']==3618 and manifest['source']==assignment_source,
         'entire preceding source producers and independently frozen original spatial proof')
''' .replace("assignment_source",repr(SOURCE))+v[end:]
v=v.replace("status='PASS_COMPLETE_SPATIAL_COLD_SOURCE_AND_ALL_ORIGINAL_INVERSES'","status='PASS_COMPLETE_SPATIAL_LOGMATH_COLD_SOURCE_AND_ALL_ORIGINAL_INVERSES'",1)
files['verify_build.py']=v
# Preserve an explicit whole-file inverse for this verifier too.
import difflib
sm=difflib.SequenceMatcher(None,old['verify_build.py'].splitlines(keepends=True),v.splitlines(keepends=True),autojunk=False)
before=old['verify_build.py'];aa=before.splitlines(keepends=True);bb=v.splitlines(keepends=True);edits=[]
for tag,a,b,c,d in sm.get_opcodes():
 if tag!='equal':edits.append(dict(before=''.join(aa[a:b]),after=''.join(bb[c:d]),count=1))
candidate=before
for e in edits:
 assert e['before'] and candidate.count(e['before'])==1,e
 candidate=candidate.replace(e['before'],e['after'],1)
assert candidate==v
for e in reversed(edits):
 assert e['after'] and candidate.count(e['after'])==1,e
 candidate=candidate.replace(e['after'],e['before'],1)
assert candidate==before
files['verifier-inverse.json']=js(dict(original=pin(before),derived=pin(v),changes=edits))
# Verifier also validates its complete original file inverse before returning.
marker="    report=dict(status='PASS_COMPLETE_SPATIAL_LOGMATH_COLD_SOURCE_AND_ALL_ORIGINAL_INVERSES',"
insert="    own_inverse=json.loads(read(HERE/'verifier-inverse.json'))\n    inverse(read(basis/'verify_build.py'),read(HERE/'verify_build.py'),own_inverse)\n"
# Keep the own inverse non-recursive by deriving its final edit set again.
v=v.replace(marker,insert+marker,1);files['verify_build.py']=v
sm=difflib.SequenceMatcher(None,before.splitlines(keepends=True),v.splitlines(keepends=True),autojunk=False);aa=before.splitlines(keepends=True);bb=v.splitlines(keepends=True);edits=[]
for tag,a,b,c,d in sm.get_opcodes():
 if tag!='equal':edits.append(dict(before=''.join(aa[a:b]),after=''.join(bb[c:d]),count=1))
candidate=before
for e in edits:
 assert e['before'] and candidate.count(e['before'])==1,e
 candidate=candidate.replace(e['before'],e['after'],1)
assert candidate==v
for e in reversed(edits):
 assert e['after'] and candidate.count(e['after'])==1,e
 candidate=candidate.replace(e['after'],e['before'],1)
assert candidate==before
files['verifier-inverse.json']=js(dict(original=pin(before),derived=pin(v),changes=edits))
manifest=dict(oldman)
manifest.update(schema='heptatorch.class-index-spatial3618.native-source.v2',source=SOURCE,functions=3618,
 source_producer_files={n:pin(c) for n,c in new.items()},
 original_spatial_source_producer_files=oldman['source_producer_files'],
 original_spatial_source=ND,
 original_spatial_source_proof=pin(files['parent3613-source-admission.json']),
 new_math_functions=['classndlog3613_'+n for n in ('eligible','lane','forward','backward_exp','backward_value')],
 changed_math_functions=['softmax_group','softmax_forward_group','back_softmax_group'])
manifest['files']={n:pin(c) for n,c in files.items()}
files['native-source-manifest.json']=js(manifest)
OUT.mkdir(parents=True,exist_ok=False)
for n,s in files.items():
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);p.chmod(0o644)
 if n.endswith('.py'):ast.parse(s,filename=n)
raw=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\n').encode()
z=gzip.compress(raw,mtime=0);(ROOT/'capsule.json.gz').write_bytes(z)
print(json.dumps(dict(files=len(files),plain=pin(raw),gzip=pin(z),manifest=pin(files['native-source-manifest.json']),controllers=[r['derived'] for r in records]),sort_keys=True))
