#!/usr/bin/env python3
"""Derive a new six-active-axis population without changing original observers."""
import ast,hashlib,importlib.util,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent
BASE=R/'basis-original';OUT=R/'fixture'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
raw=(BASE/'fixture/five-active4.py').read_bytes();assert pin(raw)==dict(bytes=25600,sha256='b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635')
s=raw.decode();tree=ast.parse(s);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='cases')
old=ast.get_source_segment(s,node)
new='''def cases():
    shape=[2,2,2,2,2,2];strides=[2,3,4,8,16,32];offset=1
    addresses=[sum(i*s for i,s in zip(indices,strides))
               for indices in itertools.product(*(range(n)for n in shape))]
    need(len(addresses)==len(set(addresses))==64
         and sorted(addresses)==[0]+list(range(2,64))+[65],
         "all six-axis addresses, both physical holes and key65 greater than count64")
    span=0;old_sufficient=True
    for stride,size in sorted(zip(strides,shape)):
        old_sufficient=old_sufficient and stride>span;span+=(size-1)*stride
    need(not old_sufficient and sum(n>1 for n in shape)==6 and span==65,
         "six active axes require the new bounded general-rank mapping")
    rows=[]
    for dtype in (5,6):
        for route in ("identity","direct_view"):
            rows.append(dict(id=f"d{dtype}-rank6-general-map-{route}",dtype=dtype,
                rank=6,shape=shape,base_strides=strides,leaf_offset=offset,
                leaf_storage_elements=offset+span+4,view_shape=shape,view_strides=strides,offset=offset,
                expected_gradient_strides=[32,16,8,4,2,1],route=route,layout_name="rank6-general-map",
                depth=2,hidden=False,clear=True,seed_layout="holes"))
    need(len(rows)==4 and len({r["id"]for r in rows})==4,
         "two dtypes times two complete actual graph routes")
    return rows'''
edits=[]
def replace(before,after,count=1):
 global s
 assert s.count(before)==count,(before,s.count(before));s=s.replace(before,after);edits.append(dict(before=before,after=after,count=count))
replace(old,new)
replace('Fresh pinned-Torch and complete native observations for five active axes in an injective typed leaf.','Fresh pinned-Torch and complete native observations for six active axes in an injective typed leaf.')
replace('PASS_FRESH_PINNED_LOADED_TORCH_FIVE_ACTIVE_LEAF4_REFERENCE','PASS_FRESH_PINNED_LOADED_TORCH_GENERAL_RANK_LEAF4_REFERENCE',2)
replace('PASS_FIVE_ACTIVE_LEAF4_NATIVE_LIFECYCLE','PASS_GENERAL_RANK_LEAF4_NATIVE_LIFECYCLE')
replace('FAIL_FIVE_ACTIVE_LEAF4_NATIVE_LIFECYCLE','FAIL_GENERAL_RANK_LEAF4_NATIVE_LIFECYCLE')
inverse=s
for e in reversed(edits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==raw;ast.parse(s)
OUT.mkdir(exist_ok=False);(OUT/'general-rank4.py').write_text(s);shutil.copytree(BASE/'fixture/source',OUT/'source')
(R/'basis-five-active4.py').write_bytes(raw)
report=dict(status='PASS_GENERAL_RANK4_COMPLETE_ORIGINAL_FIVE_ACTIVE4_SOURCE_INVERSE_ONLY',basis=pin(raw),source=pin(s.encode()),substitutions=edits,complete_original_source_byte_inverse=True,cases=4,layout_dtype_pairs=2,backward_calls=12,original_numeric_version_physical_storage_owner_retained_release_assertions_changed=False,Torch_executed=False,native_executed=False)
save(R/'source-admission.json',report)
spec=importlib.util.spec_from_file_location('source_only_general_rank4_cases',OUT/'general-rank4.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);cases=m.cases();assert len(cases)==4;save(R/'pure-cases.json',cases)
refraw=(BASE/'reference.py').read_bytes();ref=refraw.decode();refedits=[]
def refreplace(before,after,count=1):
 global ref
 assert ref.count(before)==count,(before,ref.count(before));ref=ref.replace(before,after);refedits.append(dict(before=before,after=after,count=count))
refreplace('Collect4 fresh fixed-Torch five-active-axis leaves; preserve complete original observations.','Collect4 fresh fixed-Torch general-rank leaves; preserve complete original observations.')
refreplace("FIXTURE='b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635'", "FIXTURE='"+pin(s.encode())['sha256']+"'")
refreplace("BASIS='ee14634515e3babe11fd423342ca01d167d36153fbdda81da061b453053bc6cf'","BASIS='b9b43a9e40f7a1e8170b4cf5895c42748086df79093b9a2303806bdc315ad635'")
refreplace('dict(bytes=25600,sha256=FIXTURE)','dict(bytes='+str(len(s.encode()))+',sha256=FIXTURE)')
refreplace('dict(bytes=25522,sha256=BASIS)','dict(bytes=25600,sha256=BASIS)')
refreplace('PASS_FRESH_PINNED_LOADED_TORCH_FIVE_ACTIVE_LEAF4_REFERENCE','PASS_FRESH_PINNED_LOADED_TORCH_GENERAL_RANK_LEAF4_REFERENCE')
refreplace('PASS_FRESH_FIVE_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE','PASS_FRESH_GENERAL_RANK4_COMPLETE_THREE_LOADED_TORCH_REFERENCE')
refreplace('FAIL_FIVE_ACTIVE4_FRESH_REFERENCE_SUPERVISOR','FAIL_GENERAL_RANK4_FRESH_REFERENCE_SUPERVISOR')
refreplace('earlier_unknown_five_axis_job_replaced','earlier_unknown_jobs_replaced')
inverse=ref
for e in reversed(refedits):assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==refraw;ast.parse(ref)
(R/'reference.py').write_text(ref);(R/'basis-reference.py').write_bytes(refraw)
save(R/'reference-source-inverse.json',dict(status='PASS_COMPLETE_FROZEN_REFERENCE_SUPERVISOR_SOURCE_INVERSE_ONLY',basis=pin(refraw),source=pin(ref.encode()),substitutions=refedits,complete_inverse=True,all_original_wheel_loaded_helper_input_timeout_predicates_unchanged=True,Torch_executed=False))
print(json.dumps(dict(status=report['status'],fixture=report['source'],reference=pin(ref.encode()),cases=len(cases))))
