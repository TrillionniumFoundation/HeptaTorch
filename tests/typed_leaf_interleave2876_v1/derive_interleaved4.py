import argparse,ast,hashlib,json,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASIS=ROOT.parent/'typed_leaf_layout2849_v1/fixture-v1'
raw=(BASIS/'leaf-layout24.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a'
source=raw.decode();start=source.index('def cases():\n');end=source.index('\ndef encode(',start)
original=source[start:end]
replacement='''def cases():
    rows=[]
    for dtype in (5,6):
        for route in ("identity","direct_view"):
            rows.append(dict(id=f"d{dtype}-interleaved3x2-{route}",dtype=dtype,
                rank=2,shape=[3,2],base_strides=[2,3],leaf_offset=1,
                leaf_storage_elements=13,view_shape=[3,2],view_strides=[2,3],offset=1,
                expected_gradient_strides=[2,1],route=route,layout_name="interleaved3x2",
                depth=2,hidden=False,clear=True,seed_layout="holes"))
    need(len(rows)==4 and len({r["id"]for r in rows})==4,
         "one injective interleaved leaf times two dtypes times two actual graph routes")
    return rows
'''
edits=[(original,replacement),
 ('six typed leaf layouts.','one injective interleaved typed leaf layout.'),
 ('PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_LAYOUT24_REFERENCE','PASS_FRESH_PINNED_LOADED_TORCH_INTERLEAVED_LEAF4_REFERENCE'),
 ('cases=24,layout_dtype_pairs=12,backward_calls=72','cases=4,layout_dtype_pairs=2,backward_calls=12'),
 ('PASS_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE','PASS_INTERLEAVED_LEAF4_NATIVE_LIFECYCLE'),
 ('FAIL_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE','FAIL_INTERLEAVED_LEAF4_NATIVE_LIFECYCLE'),
 ('len(results)==24','len(results)==4'),
 ('planned_cases=24,layout_dtype_pairs=12','planned_cases=4,layout_dtype_pairs=2')]
changed=source;proof=[]
for before,after in edits:
    count=changed.count(before);assert count==(2 if before in ['PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_LAYOUT24_REFERENCE','len(results)==24']else 1)
    changed=changed.replace(before,after);proof.append(dict(before=before,after=after,count=count))
inverse=changed
for edit in reversed(proof):
    assert inverse.count(edit['after'])==edit['count'];inverse=inverse.replace(edit['after'],edit['before'])
assert inverse==source
ast.parse(changed)
parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True)
out=parser.parse_args().output;out.mkdir(parents=True,exist_ok=False)
(out/'interleaved4.py').write_text(changed)
shutil.copytree(BASIS/'source',out/'source')
def pin(path):
    data=Path(path).read_bytes();return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
report=dict(status='PASS_COMPLETE_LAYOUT24_OBSERVER_SOURCE_INVERSE_ONLY',basis=pin(BASIS/'leaf-layout24.py'),
    fixture=pin(out/'interleaved4.py'),substitutions=proof,complete_original_source_byte_inverse=True,
    original_numeric_version_physical_storage_owner_retained_release_assertions_changed=False,
    original_helper_sources={p.name:pin(p)for p in sorted((out/'source').iterdir())},
    new_cases=4,actual_Torch_executed=False,actual_native_executed=False,full_pytorch_rewrite_complete=False)
(out/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k]for k in ['status','basis','fixture','new_cases']}))
