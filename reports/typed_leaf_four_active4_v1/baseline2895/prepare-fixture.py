#!/usr/bin/env python3
"""Freeze a four-active-axis population with complete original32 source inverse."""
from pathlib import Path
import ast,hashlib,json,shutil
ROOT=Path('/dev/shm/heptatorch-positive-leaf-frontier2895-c10d-v1')
REPO=Path('/dev/shm/heptatorch-hole2895-original56-ci-v1/repository-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def edit(current,before,after,count,edits):
 assert current.count(before)==count,(before,current.count(before),count)
 edits.append(dict(before=before,after=after,count=count));return current.replace(before,after)
basis=(REPO/'tests/typed_leaf_three_active4_v1/basis-interleaved32.py').read_bytes()
old=(REPO/'tests/typed_leaf_three_active4_v1/fixture/three-active4.py').read_bytes()
assert pin(basis)==dict(bytes=26446,sha256='cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c')
assert pin(old)==dict(bytes=25481,sha256='a83cf87df44ede7b85a3e2e60cb4fabf0790137f54ca663df5d136ab7f897641')
prior=json.loads((REPO/'tests/typed_leaf_three_active4_v1/source-admission.json').read_bytes())
current=basis.decode()
for row in prior['substitutions']:
 assert current.count(row['before'])==row['count']
 current=current.replace(row['before'],row['after'])
assert current.encode()==old
oldcases=current[current.index('def cases():\n'):current.index('\ndef encode(')]
newcases='''def cases():
    shape=[2,2,2,2];strides=[2,3,4,8];offset=1
    addresses=[sum(i*s for i,s in zip(indices,strides))
               for indices in itertools.product(*(range(n)for n in shape))]
    need(addresses==[0,8,4,12,3,11,7,15,2,10,6,14,5,13,9,17]
         and len(set(addresses))==16,
         "exact complete injectivity of the four-axis physical leaf")
    span=0;old_sufficient=True
    for stride,size in sorted(zip(strides,shape)):
        old_sufficient=old_sufficient and stride>span;span+=(size-1)*stride
    need(not old_sufficient and sum(n>1 for n in shape)==4 and span==17,
         "four active axes exercise the remaining actual2895 geometry domain")
    rows=[]
    for dtype in (5,6):
        for route in ("identity","direct_view"):
            rows.append(dict(id=f"d{dtype}-rank4-four-active-{route}",dtype=dtype,
                rank=4,shape=shape,base_strides=strides,leaf_offset=offset,
                leaf_storage_elements=offset+span+4,view_shape=shape,view_strides=strides,offset=offset,
                expected_gradient_strides=[8,4,2,1],route=route,layout_name="rank4-four-active",
                depth=2,hidden=False,clear=True,seed_layout="holes"))
    need(len(rows)==4 and len({r["id"]for r in rows})==4,
         "two dtypes times two complete actual graph routes")
    return rows
'''
edits=list(prior['substitutions'])
current=edit(current,oldcases,newcases,1,edits)
current=edit(current,'Fresh pinned-Torch and complete native observations for eight injective interleaved typed leaf layouts.',
 'Fresh pinned-Torch and complete native observations for four active axes in an injective typed leaf.',1,edits)
current=edit(current,'THREE_ACTIVE_LEAF4','FOUR_ACTIVE_LEAF4',4,edits)
reverse=current
for row in reversed(edits):
 assert reverse.count(row['after'])==row['count'],row['after'][:80]
 reverse=reverse.replace(row['after'],row['before'])
assert reverse.encode()==basis
fixture=ROOT/'fixture';fixture.mkdir();(fixture/'source').mkdir()
(fixture/'four-active4.py').write_text(current)
(ROOT/'basis-interleaved32.py').write_bytes(basis)
for p in (REPO/'tests/typed_leaf_interleave32_v1/fixture/source').iterdir():
 if p.name in ('protocol.py','owner_client.py','owner_memory.py','reference_identity.py'):
  shutil.copy2(p,fixture/'source'/p.name)
ast.parse(current)
proof=dict(status='PASS_COMPLETE_ORIGINAL32_OBSERVER_SOURCE_INVERSE_ONLY',
 source=pin(current.encode()),basis=pin(basis),cases=4,layout_dtype_pairs=2,backward_calls=12,
 substitutions=edits,complete_original_source_byte_inverse=True,
 original_numeric_version_physical_storage_owner_retained_release_assertions_changed=False,
 actual_native_executed=False,fresh_Torch_executed=False,full_pytorch_rewrite_complete=False)
save(ROOT/'source-admission.json',proof)
refbasis=(REPO/'tests/typed_leaf_hole2894_v1/basis-reference4.py').read_bytes()
ref=refbasis.decode();redits=[]
ref=edit(ref,'a83cf87df44ede7b85a3e2e60cb4fabf0790137f54ca663df5d136ab7f897641',proof['source']['sha256'],1,redits)
ref=edit(ref,'bytes=25481,sha256=FIXTURE','bytes='+str(proof['source']['bytes'])+',sha256=FIXTURE',1,redits)
ref=edit(ref,'three-active-axis leaves','four-active-axis leaves',1,redits)
ref=edit(ref,'THREE_ACTIVE','FOUR_ACTIVE',3,redits)
reverse=ref
for row in reversed(redits):
 assert reverse.count(row['after'])==row['count']
 reverse=reverse.replace(row['after'],row['before'])
assert reverse.encode()==refbasis
ast.parse(ref)
(ROOT/'reference4.py').write_text(ref);(ROOT/'basis-reference4.py').write_bytes(refbasis)
save(ROOT/'reference-source-inverse.json',dict(status='PASS_WHOLE_REFERENCE_SUPERVISOR_INVERSE_ONLY',
 source=pin(ref.encode()),basis=pin(refbasis),edits=redits,
 complete_original_source_byte_inverse=True,original900_second_deadline_unchanged=True,
 whole_wheel_three_loaded_members_four_helpers_before_after_unchanged=True,
 new_native_executed=False,new_Torch_executed=False))
module={};exec(compile(ast.Module(body=[n for n in ast.parse(current).body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))],type_ignores=[]),'<pure-cases>','exec'),module)
cases=module['cases']()
assert len(cases)==4
save(ROOT/'pure-case-geometry.json',dict(status='PASS_PURE_INTEGER_GEOMETRY_ONLY',cases=cases,
 source=proof['source'],physical_offsets=[0,8,4,12,3,11,7,15,2,10,6,14,5,13,9,17],
 physical_holes=[1,16],all_logical_addresses_unique=True,new_Torch_executed=False,new_native_executed=False))
print(json.dumps(dict(status='PASS_FOUR_ACTIVE4_COMPLETE_OBSERVER_AND_REFERENCE_SOURCE_INVERSES_ONLY',
 fixture=proof['source'],reference=pin(ref.encode()),cases=4)),flush=True)

