import ast, hashlib, json
from pathlib import Path

U=Path('/tmp/HeptaTorch-retained96-union3168-source-v1')
R=U/'repository'
P=R/'tests/f64_retained_optimizer_union3168_v2'
W=Path('/tmp/HeptaTorch-retained96-native-source-v1')
E=P/'evidence/H-source-request-v1'
E.mkdir(parents=True,exist_ok=False)

def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def apply(raw,edits):
 text=raw.decode()
 for before,after,count in edits:
  assert text.count(before)==count and after not in text
  text=text.replace(before,after)
 inverse=text
 for before,after,count in reversed(edits):
  assert inverse.count(after)==count
  inverse=inverse.replace(after,before)
 assert inverse.encode()==raw
 return text

old_wrapper_path=W/'repository/tests/f64_retained_optimizer_v4/evidence/H-source-request-v1/bootstrap.py'
old_wrapper=old_wrapper_path.read_bytes()
assert pin(old_wrapper)==dict(bytes=176250,sha256='d7e6af8eaf5bfece31560cd2108023c01c1eec30a992151c9f8aae33a3654531')
old_text=old_wrapper.decode()
module=ast.parse(old_text)
assignments={node.targets[0].id:ast.get_source_segment(old_text,node) for node in module.body if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)}
values={node.targets[0].id:ast.literal_eval(node.value) for node in module.body if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ('PAYLOAD','CHANGES','EXPECTED')}
original=W/'repository/tests/f64_retained_optimizer_v2/evidence/H-native-reader-source-v1/bootstrap.py'
raw=original.read_bytes()
assert pin(raw)==dict(bytes=613906,sha256='3ee8bec24901cfee9ec76feac97fa464b7603bc7d4686db836c605bd2e9c119e')

new_source=json.loads((U/'actual-observed-profile-source-v1/source/report.json').read_bytes())
assert new_source['status']=='PASS_COMPLETE_SOURCE_ONLY' and len(new_source['inputs_before'])==284
assert new_source['inputs_before']==new_source['inputs_after']
assert not new_source['native_executed'] and not new_source['Torch_executed']
all_inputs={str(Path(path).relative_to(R)):expected for path,expected in new_source['inputs_before'].items()}
new_files={str(path.relative_to(R)):path.read_text() for path in sorted(P.iterdir()) if path.is_file()}
assert len(new_files)==11
basis={path:expected for path,expected in all_inputs.items() if path not in new_files}
assert len(basis)==273
previous=json.loads((W/'scope-source-complete-readback-v1/report.json').read_bytes())
assert len(previous['inputs_before'])==245 and previous['inputs_before']==previous['inputs_after']
HROOT=Path('/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository')
known={str(Path(path).relative_to(HROOT)):expected for path,expected in previous['inputs_before'].items()}
for path,expected in all_inputs.items():
 assert pin((R/path).read_bytes())==expected
for path in set(basis)&set(known):
 assert basis[path]==known[path]
fixed={path:(R/path).read_text() for path in sorted(set(basis)-set(known))}
assert len(fixed)==28
payload=dict(schema='heptatorch.retained96.union3168.scope-corrected.create-only-source-and-reference-reader.v1',source_commit='bc91c4d7a255c7ff1673d7cf657f9e54e0ed33a1',prior_reference_source_commit='7df4cc62264e429a5712fd8c9e1b1f9009d00eec',shared_source_commit='a4832b3a60882b8a78d35a0e05def69e3217abd3',basis_files=basis,fixed_dependency_files=fixed,files=new_files)
payload_raw=json.dumps(payload,separators=(',',':'),ensure_ascii=False)
changes=[]
for before,after,count in values['CHANGES']:
 after=after.replace('/tmp/HeptaTorch-f64-retained96-scope-corrected-native-source-v1','/tmp/HeptaTorch-retained96-union3168-scope-native-source-v1')
 after=after.replace('tests/f64_retained_optimizer_v4','tests/f64_retained_optimizer_union3168_v2')
 changes.append((before,after,count))
original_text=raw.decode()
payload_line=next(line for line in original_text.splitlines() if line.startswith('payload_raw='))
expected_line=next(line for line in original_text.splitlines() if line.startswith('expected_payload='))
effective=apply(raw,[(payload_line,'payload_raw='+repr(payload_raw),1),(expected_line,'expected_payload='+repr(pin(payload_raw.encode())),1)]+changes)
compile(effective,'union3168-complete-source-controller.py','exec',dont_inherit=True,optimize=0)
wrapper_edits=[
 (assignments['PAYLOAD'],'PAYLOAD='+repr(payload_raw),1),
 (assignments['CHANGES'],'CHANGES='+repr(changes),1),
 (assignments['EXPECTED'],'EXPECTED='+repr(pin(effective.encode())),1),
 (assignments['OUT'],'OUT=Path("/tmp/HeptaTorch-retained96-union3168-scope-source-derivation-v1")',1),
]
wrapper=apply(old_wrapper,wrapper_edits)
compile(wrapper,'union3168-complete-source-bootstrap.py','exec',dont_inherit=True,optimize=0)
assert original.read_bytes()==raw and old_wrapper_path.read_bytes()==old_wrapper
(E/'bootstrap.py').write_text(wrapper)
save(E/'source-specification.json',dict(schema=payload['schema'],source_commit=payload['source_commit'],shared_source_commit=payload['shared_source_commit'],basis_controller=pin(raw),prior_wrapper=pin(old_wrapper),bootstrap=pin(wrapper.encode()),effective_controller=pin(effective.encode()),basis_files=basis,new_file_pins={p:pin(t.encode()) for p,t in new_files.items()},fixed_dependency_pins={p:pin(t.encode()) for p,t in fixed.items()},whole_original_controller_inverse=True,whole_previous_wrapper_inverse=True,original_reference_and_resource_predicates_unchanged=True))
save(E/'actual-primary-request-preflight.json',dict(status='PASS_COMPLETE_UNION_SOURCE_CONTROLLER_AND_WRAPPER_INVERSES',original=pin(raw),previous_wrapper=pin(old_wrapper),bootstrap=pin(wrapper.encode()),effective=pin(effective.encode()),whole_original_controller_inverse=True,whole_previous_wrapper_inverse=True,original_controller_edits=7,wrapper_edits=4,basis_files=len(basis),new_producers=len(new_files),exact_missing_dependency_payloads=len(fixed),actual_native_or_Torch=False,actual_complete_reference_readback=False))
print(json.dumps(dict(status='PASS_SOURCE_REQUEST_ONLY',bootstrap=pin(wrapper.encode()),basis_files=len(basis),new_files=len(new_files),fixed=len(fixed))))
