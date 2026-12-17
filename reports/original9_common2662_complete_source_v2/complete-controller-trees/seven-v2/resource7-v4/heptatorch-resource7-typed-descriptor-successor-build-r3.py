"""Preserve every original resource predicate and prove the tenth current source route."""
import ast,hashlib,json
from pathlib import Path
OLD=Path('/home/agent/heptatorch-original9-common2662-v2/packages/original9_resource7_unified2662_v2')
OUT=Path('/home/agent/heptatorch-resource7-common2662-v3')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def pin(b,mode=420):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=mode)
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
route='''    typed_alias="f64ad_previous_typed_descriptor"
    typed_body=actual["typed_descriptor"]
    need(sha(typed_body)=="1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83",
         "entire exact current typed descriptor dispatch")
    need(rename(actual[typed_alias],typed_alias,"typed_descriptor")==baseline["typed_descriptor"],
         "whole original typed descriptor declaration-only inverse")
    prefix=typed_body.split(b"block f64(",1)[0]
    expected_prefix=b'fn typed_descriptor(start_s:mutbuf,start_rank:u64,start_shape:u64,start_requires:u64,start_own:u64,start_dtype:u64) -> (u64) effects(read,write,trap) entry(start)\\nblock start(start_s:mutbuf,start_rank:u64,start_shape:u64,start_requires:u64,start_own:u64,start_dtype:u64)\\n  v1:u64 = const() {"value":4}\\n  v2:bool = compare.eq(start_dtype,v1)\\n  v3:u64 = const() {"value":1}\\n  v4:bool = compare.eq(start_requires,v3)\\n  v5:bool = bool.and(v2,v4)\\n  branch v5 f64(start_s,start_rank,start_shape,start_requires,start_own,start_dtype) legacy(start_s,start_rank,start_shape,start_requires,start_own,start_dtype)\\n'
    expected_legacy=b'block legacy(legacy_s:mutbuf,legacy_rank:u64,legacy_shape:u64,legacy_requires:u64,legacy_own:u64,legacy_dtype:u64)\\n  v17:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype) {"function":"f64ad_previous_typed_descriptor"}\\n  ret(v17)\\n'
    need(prefix==expected_prefix and typed_body.count(expected_legacy)==1,
         "entire pure selection and complete unchanged six-argument fallback")
    domain=[]
    for dtype in range(4):
        for requires in (0,1):
            v1=4;v2=dtype==v1;v3=1;v4=requires==v3;v5=v2 and v4
            need(v5 is False,"every original dtype and requires value selects unchanged descriptor")
            domain.append(dict(dtype=dtype,requires=requires,selected_branch="legacy",selection_has_calls=False))
    inverses["typed_descriptor"]=dict(alias=typed_alias,alias_sha256=sha(actual[typed_alias]),
        actual_sha256=sha(typed_body),original800_sha256=sha(baseline["typed_descriptor"]),
        whole_declaration_inverse_exact=True,complete_selection_bytes=expected_prefix.hex(),
        complete_legacy_bytes=expected_legacy.hex(),original_dtype_requires_domain=domain,
        all_original_arguments_preserved=True,allocation_and_Owner_predicates_changed=False,
        new_F64_AD_branch_outside_original_dtype_domain=True)
'''
path_edits=[
 ('    "scalar_previous_incoming_mark_preserve_targets", "so_audit_records", "to_command",\n}',
  '    "scalar_previous_incoming_mark_preserve_targets", "so_audit_records", "to_command", "typed_descriptor",\n}',1,'all59 original obligations with the measured tenth changed body'),
 ('"all59 original allocation obligations and the exact nine current changes"',
  '"all59 original allocation obligations and the exact ten current changes"',1,'actual source delta cardinality'),
 ('    inverses={}\n','    inverses={}\n'+route,1,'complete declaration inverse and original dtype0..3 path proof for new F64 AD descriptor wrapper'),
 ('unchanged_obligation_count=50,','unchanged_obligation_count=49,',1,'same59 obligations with49 unchanged and10 explicitly proved routes'),
]
old=(OLD/'entry.py').read_bytes();text=old.decode()
marker='''        allowed = {"prove"}
'''
assert text.count(marker)==1
addition='        edits += '+repr([(a.encode(),b.encode(),n,r) for a,b,n,r in path_edits])+'\n'
after=addition+marker
assert after not in text
text=text.replace(marker,after)
current=text.encode();compile(current,'entry.py','exec')
assert text.replace(after,marker).encode()==old
def defs(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=defs(old),defs(current);assert set(a)==set(b) and {n for n in a if a[n]!=b[n]}=={'derive'}
# The old entire source-path program is independently tested against the same counted edits.
basis=Path('/home/agent/heptatorch-nine-original-basis79-v1/tools/current_runtime/resource7_common2019_v1/source_paths.py').read_bytes()
derived=basis
for before,after,count,reason in path_edits:
 before,after=before.encode(),after.encode();assert derived.count(before)==count and after not in derived,reason
 derived=derived.replace(before,after)
compile(derived,'source_paths.py','exec')
for before,after,count,reason in reversed(path_edits):
 before,after=before.encode(),after.encode();assert derived.count(after)==count,reason;derived=derived.replace(after,before)
assert derived==basis
OUT.mkdir()
files={}
for p in sorted(OLD.rglob('*')):
 if p.is_file():
  rel=p.relative_to(OLD).as_posix();raw=p.read_bytes();files['predecessor-v2/'+rel]=(raw,p.stat().st_mode&511)
  if rel!='source-inverse.json':files[rel]=(raw,p.stat().st_mode&511)
files['entry.py']=(current,420)
files['README.md']=(b'# Original Resource7 on common2662: tenth explicit source route\n\nThe old v2 all59/nine-change preflight failed and remains unchanged. This version preserves every original numerical, complete Owner, allocation-budget, process and case predicate. The same59 obligations now contain49 byte-identical bodies and10 explicitly proved source routes. The additional typed_descriptor wrapper has a complete declaration-only inverse through f64ad_previous_typed_descriptor; all original dtype0..3/require0..1 selections take the original six-argument fallback. The F64 AD branch is outside that original observed domain. All nine prior route proofs run unchanged. Actual seven-case native execution and independent pure qualification are still required.\n',420)
oldproof=json.loads((OLD/'source-inverse.json').read_bytes())
derivations={}
for name,row in oldproof['derivations'].items():
 row=dict(row);row['original_path']='predecessor-v2/'+row['original_path'];derivations['predecessor-v2/'+name]=row
for name,(raw,mode) in files.items():
 if name.startswith('predecessor-v2/') or name=='README.md':continue
 if name=='entry.py':edits=[dict(before=marker,after=addition+marker,count=1,reason='exact additional typed descriptor source-path proof; no runtime predicate changes')]
 else:edits=[]
 derivations[name]=dict(original_path='predecessor-v2/'+name,edits=edits,whole_original_inverse_exact=True)
proof=dict(schema='heptatorch.original9.common2662.full-wrapper-inverse.v1',source_sha256=SOURCE,native_sha256=IMAGE,
 files={k:pin(v[0],v[1]) for k,v in files.items()},derivations=derivations,external_inputs=oldproof['external_inputs'],
 original_cases=7,original_source_obligations=59,unchanged_obligations=49,explicit_changed_obligations=10,
 original_numeric_Owner_threshold_and_case_predicates_changed=False,old_v2_failed_preflight_modified=False,
 native_executed=False,Torch_executed=False,full_project_status='HOLD')
files['source-inverse.json']=(enc(proof),420)
for name,(raw,mode) in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(mode)
print(json.dumps(dict(files=len(files),bytes=sum(len(v[0]) for v in files.values()),entry=pin(current),complete_source_inverse=pin(enc(proof))),sort_keys=True))

