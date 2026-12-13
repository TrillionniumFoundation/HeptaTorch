#!/usr/bin/env python3
"""Package the complete inactive source and original local static evidence."""
from pathlib import Path
import hashlib,json,re
P=Path(__file__).resolve().parent
O=P/'inactive-v1'
def pin(data):
 b=data.encode() if isinstance(data,str) else data
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(value):return json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n'
def create(path,text):
 with path.open('x',encoding='utf-8',newline='') as f:f.write(text)
parent=(P/'parent1493-data-alias-fixed.hepta').read_text()
candidate=(O/'aggregate.hepta').read_text()
inverse=json.loads((O/'whole-source-inverse.json').read_text())
assert pin(parent)==inverse['parent'] and pin(candidate)==inverse['candidate']
pattern=r'^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n)'
defs={n:t for t,n in re.findall(pattern,candidate,re.M)}
old={n:t for t,n in re.findall(pattern,parent,re.M)}
assert len(defs)==1512 and len(old)==1493
roots=sorted(set(inverse['added_functions'])|set(inverse['modified_functions']))
seen=set();external=set();todo=list(roots)
while todo:
 n=todo.pop()
 if n in seen:continue
 if n not in defs:external.add(n);continue
 seen.add(n);todo.extend(re.findall(r'"function"\s*:\s*"([A-Za-z_0-9]+)"',defs[n]))
assert len(seen)==102 and external=={'round_bf16','round_f16'}
files=[]
def item(name,text,role,origin=None):
 row=dict(name=name,text=text,**pin(text),role=role)
 if origin is not None:row['origin']=origin
 assert name not in {r['name']for r in files}
 files.append(row)
for name in ['build_inactive.py','verify_static_types.py','verify_static_types-v0-before-signature-decoding.py','package_inactive.py','fixed-builder.py','explicit-data-alias-parent-inverse.json','complete-audit-inputs.json','original-static-execution-SDK.json']:
 item(name,(P/name).read_text(),'generator_and_complete_original_basis')
for f in sorted(O.rglob('*')):
 if f.is_file()and f.name!='aggregate.hepta':item('inactive-v1/'+f.relative_to(O).as_posix(),f.read_text(),'inactive_source_or_local_static_result')
for n in sorted(seen-set(roots)):
 assert defs[n]==old[n]
 item('unchanged-call-closure/'+n+'.hepta',defs[n],'complete_unchanged_parent_function',inverse['parent'])
for n in sorted({r['original']for r in inverse['derived_new_helpers'].values()}):
 item('whole-helper-preimages/'+n+'.hepta',old[n],'complete_preimage_of_new_geometry_helper',inverse['parent'])
closure=dict(roots=roots,defined_functions=len(seen),unchanged_parent_functions=len(seen-set(roots)),external_functions=sorted(external),functions=[dict(name=n,**pin(defs[n]))for n in sorted(seen)],scope='Complete direct-call DFS from all 19 added and both changed bodies; unchanged outer dispatcher is not a root.')
readme='''# Inactive where conversion-layout successor

This independent 1512-function candidate derives from the explicit data-alias-fixed 1493 source 0433ad83. The current 247-source qualifier retains source69caa8 and ELF144944. No qualification transfers.

The original F32/F64 to F64 and I64/F32 to F32 promotions keep their value casts. New private geometry records represent the layout of the frozen upstream conversion. Data reads still use each original operand's address, stride and element width, and selected values undergo the existing single cast. Same-dtype opaque words and all original commands remain unchanged.

The original dense path remains. A newly admitted non-dense converted operand has at most262144 elements and retains the original rank/stride/width restrictions. Empty converted inputs use the original dense predicate. This is a bounded CPU noAD proposal, not the complete upstream dtype/schema domain.

19 functions are added and two complete bodies change;1491 other parent bodies retain exact text and order. All existing context fields and four rank-dependent arrays retain offsets. Private geometry adds192 fixed bytes and24 bytes per dimension:448+56r total,4032 bytes at rank64. No public Tensor/Storage/Version is added. Failure rollback still depends on the original public Owner trial; no direct-entry cleanup or OOM qualification is claimed.

The unchanged fixed builder parser and independent local SSA/call/branch typing checker have run. Those are static results only. No new SOURCE, compiler, Torch reference, candidate/native/pure execution or default entry has run. The first checker failed on its own bytes-versus-string signature representation; its full source and raw SDK remain. The corrected checker only decodes its local signature comparison representation.

Frozen upstream sources support this design, but real observations of newly admitted gapped, overlapping, zero-stride and empty promoted inputs remain pending. Original fixed48 cases44/45 are Torch broadcasting errors and remain refusals. No old expectation or observation is rewritten.
'''
item('README.md',readme,'explicit_scope_and_execution_boundary')
review=dict(schema='heptatorch.where-conversion-layout1512-complete-inactive-review.v1',status='INACTIVE_SOURCE_WITH_LOCAL_STATIC_RESULTS_ONLY',explicit_parent=inverse['parent'],explicit_parent_actual_Git='28854607c07c251218a7f051f70d98fcdc2a0891',candidate=inverse['candidate'],candidate_actual_Git_created=False,unchanged_247_qualifier_parent_source_sha256='69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c',unchanged_247_qualifier_ELF_sha256='144944237dbf54b72f8787ba42a1e3030c5c4a9dd20a157765aee24bffded03d',whole_parent_inverse=True,complete_delegation_closure=closure,files=files,remote_execution=dict(SOURCE=False,compiler=False,native=False,Torch=False,pure_replay=False),new_reference_status='not executed; source-based layout inference only')
text=js(review);create(P/'complete-inactive-review-v1.json',text)
create(P/'complete-inactive-manifest-v1.json',js(dict(schema=review['schema'],status=review['status'],candidate=review['candidate'],files=[{k:v for k,v in r.items()if k!='text'}for r in files],review=pin(text))))
print(json.dumps(dict(files=len(files),review=pin(text),closure_functions=len(seen),candidate=pin(candidate)),sort_keys=True))
